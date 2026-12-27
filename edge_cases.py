import unittest
from argreed import OptionError, Parser

def make():
    p = Parser("tool")
    for n, s in (("all","a"),("brief","b"),("check","c"),("verbose","v")):
        p.add_option(n, s)
    p.add_option("output", "o", value=True)
    p.add_option("long-only")
    return p

def err(argv):
    try:
        make().parse(argv)
    except OptionError as e:
        return str(e)
    raise AssertionError("no error for %r" % (argv,))

class Edge(unittest.TestCase):
    def test_value_taken_as_written(self):
        for argv, want in ((["-o=x"], "=x"), (["-o-a"], "-a"), (["-o--"], "--"), (["-vo-"], "-"),
                           (["-oo"], "o"), (["-o a b"], " a b"), (["-ao", ""], ""), (["-o", "--"], "--"),
                           (["-vo", "-a"], "-a"), (["-vo", "--all"], "--all")):
            v, rest = make().parse(argv)
            self.assertEqual(v["output"], want, argv)
            self.assertEqual(rest, [])
            self.assertIs(v["all"], argv[0].startswith("-a"))
    def test_value_in_next_arg_consumes_double_dash(self):
        v, rest = make().parse(["-vo", "--", "-a"])
        self.assertEqual((v["output"], v["all"], rest), ("--", True, []))
    def test_errors(self):
        self.assertEqual(err(["-a-"]), "unknown option: --")
        self.assertEqual(err(["-a=b"]), "unknown option: -=")
        self.assertEqual(err(["-xo"]), "unknown option: -x")
        self.assertEqual(err(["-x"]), "unknown option: -x")
        self.assertEqual(err(["-ab", "-cz"]), "unknown option: -z")
        self.assertEqual(err(["-abo"]), "option -o needs a value")
        self.assertEqual(err(["-o"]), "option -o needs a value")
        self.assertEqual(err(["-a "]), "unknown option: - ")
        self.assertEqual(err(["-al"]), "unknown option: -l")
    def test_letters_after_value_option_not_checked(self):
        v, _ = make().parse(["-aoxyz"])
        self.assertEqual((v["all"], v["output"]), (True, "xyz"))
    def test_repeats_and_order(self):
        v, rest = make().parse(["x", "-aa", "y", "-bo1", "-o2", "z", "-co", "3"])
        self.assertEqual(rest, ["x", "y", "z"])
        self.assertEqual((v["all"], v["brief"], v["check"], v["output"], v["verbose"]), (True, True, True, "3", False))
    def test_after_double_dash_and_dash(self):
        v, rest = make().parse(["-", "-a", "--", "-bo", "-"])
        self.assertEqual(rest, ["-", "-bo", "-"])
        self.assertIs(v["brief"], False)
    def test_argv_untouched_and_types(self):
        argv = ["-vo", "f", "-ab"]
        v, _ = make().parse(argv)
        self.assertEqual(argv, ["-vo", "f", "-ab"])
        self.assertIs(v["all"], True); self.assertIs(v["check"], False)
        v, _ = make().parse(("-ab",))
        self.assertIs(v["brief"], True)
    def test_long_unchanged(self):
        v, _ = make().parse(["--output=-ab", "--long-only"])
        self.assertEqual(v["output"], "-ab"); self.assertIs(v["long_only"], True)
        self.assertEqual(err(["--ab"]), "unknown option: --ab")
    def test_nonascii_and_digit_letters(self):
        p = Parser("t"); p.add_option("eins", "1"); p.add_option("uml", "é"); p.add_option("num", "n", value=True)
        v, _ = p.parse(["-1én5"])
        self.assertEqual((v["eins"], v["uml"], v["num"]), (True, True, "5"))
    def test_store_hook_sees_each_option(self):
        seen = []
        class P(Parser):
            def store(self, values, option, value):
                seen.append((option.name, value)); super().store(values, option, value)
        p = P("t"); p.add_option("all", "a"); p.add_option("out", "o", value=True)
        p.parse(["-aofile"])
        self.assertEqual(seen, [("all", True), ("out", "file")])
unittest.main()
