import sys
if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        import unittest; unittest.main(module="tests", argv=["tests"], verbosity=2)
    elif len(sys.argv) > 1 and sys.argv[1] == "run":
        import experiments; experiments.run_all()
    else:
        if "classic" in sys.argv: import gui; gui.App().mainloop()
        else: import app; app.main()
