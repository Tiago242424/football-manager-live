Suites out of the default run (tests/run_all.sh):
- board_test, load_test, sync_test: drive the removed private-league "create/join code" flow; sync_test also needs a production export at /tmp/replay/rows.json.
- mod_test: takes a mod file argument (python3 tests/retired/mod_test.py MODFILE).
- account_test: sign-up/sign-in flow against a stand-in auth service; its short-password check no longer sees the message. Needs an owner to port to the Play flow.
