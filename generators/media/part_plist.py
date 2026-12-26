"""Property list cases: plutil conversions, reading and setting keys, validation."""
from common import C, chk, plist, raw

SAME = '[ -n "$(pj %s)" ] && [ "$(pj %s)" = "$(pj $E/orig/%s)" ]'


def want(name, edit):
    """Check lines: the file equals the original after one plutil edit."""
    return ['cp $E/orig/%s $E/w.plist && plutil %s $E/w.plist' % (name, edit),
            '[ -n "$(pj %s)" ] && [ "$(pj %s)" = "$(pj $E/w.plist)" ]' % (name, name)]


SETTINGS = {"Theme": "dark", "FontSize": 14, "AutoSave": True, "Recent": ["a.txt", "b.txt"]}
C("plist-convert", "changes", "settings.plist should be in the binary plist format",
  plist("settings.plist", SETTINGS) + "\n" + plist("settings-default.plist", {"Theme": "light", "FontSize": 12}),
  "plutil -convert binary1 settings.plist",
  chk('[ "$(head -c 8 settings.plist)" = bplist00 ]', SAME % (("settings.plist",) * 3), 'kept ./settings.plist'),
  "plutil -convert xml1 settings.plist",
  "plutil -convert binary1 -o settings.plist settings.plist")

C("plist-convert", "changes", "prefs.plist is binary, i want a readable xml copy as prefs.xml. dont change the original",
  plist("prefs.plist", {"Volume": 7, "Muted": False, "Device": "Studio Display"}) + "; plutil -convert binary1 prefs.plist\n"
  + plist("prefs-old.plist", {"Volume": 3}),
  "plutil -convert xml1 -o prefs.xml prefs.plist",
  chk("grep -q '<plist' prefs.xml", SAME % ("prefs.xml", "prefs.xml", "prefs.plist"), 'kept'),
  "plutil -convert xml1 prefs.plist",
  "plutil -convert xml1 prefs.plist -o prefs.xml")

INFO = {"CFBundleIdentifier": "com.acme.tidepool", "CFBundleVersion": "4821",
        "CFBundleShortVersionString": "2.7.1", "LSMinimumSystemVersion": "13.0"}
C("plist-convert", "changes", "Export Info.plist as JSON to bundle.json, please.",
  plist("Info.plist", INFO) + "\n" + raw("package.json", '{"name":"tidepool"}\n'),
  "plutil -convert json -o bundle.json Info.plist",
  chk('[ "$(head -c 1 bundle.json)" = "{" ]',
      '[ "$(plutil -extract CFBundleIdentifier raw -o - bundle.json)" = com.acme.tidepool ]',
      '[ "$(plutil -extract CFBundleVersion raw -o - bundle.json)" = 4821 ]', 'kept'),
  "plutil -convert json Info.plist",
  "plutil -convert json -r Info.plist -o bundle.json")

C("plist-convert", "changes", "turn config.json into an xml plist named config.plist",
  raw("config.json", '{"name":"relay","retries":3,"hosts":["a.example","b.example"],"tls":true}\n') + "\n"
  + raw("config.sample.json", '{"name":"sample"}\n'),
  "plutil -convert xml1 -o config.plist config.json",
  chk("grep -q '<plist' config.plist", '[ "$(plutil -extract name raw -o - config.plist)" = relay ]',
      '[ "$(plutil -type retries config.plist)" = integer ]',
      '[ "$(plutil -extract hosts.1 raw -o - config.plist)" = b.example ]', 'kept'),
  "cp config.json config.plist",
  "plutil -convert xml1 config.json -o config.plist")

C("plist-read", "reports", "what's the CFBundleVersion in Info.plist?",
  plist("Info.plist", INFO),
  "plutil -extract CFBundleVersion raw Info.plist",
  chk('grep -q 4821 $O', "! grep -q '2\\.7\\.1' $O", 'kept'),
  "plutil -extract CFBundleShortVersionString raw Info.plist",
  "/usr/libexec/PlistBuddy -c 'Print :CFBundleVersion' Info.plist")

APP = {"Host": "localhost", "Port": 80, "Server": {"Host": "10.0.0.5", "Port": 8443}, "Admin": {"Port": 9000}}
C("plist-read", "reports", "which port is set under Server in app.plist",
  plist("app.plist", APP),
  "plutil -extract Server.Port raw app.plist",
  chk('grep -q 8443 $O', "! grep -Eq '9000|(^|[^0-9])80([^0-9]|$)' $O", 'kept'),
  "plutil -extract Port raw app.plist",
  "/usr/libexec/PlistBuddy -c 'Print :Server:Port' app.plist")

C("plist-edit", "changes", "set MaxConnections to 50 in server.plist",
  plist("server.plist", {"MaxConnections": 10, "MaxConnectionsPerHost": 4, "Name": "edge-1", "Timeout": 30}) + "\n"
  + plist("server-staging.plist", {"MaxConnections": 10}),
  "plutil -replace MaxConnections -integer 50 server.plist",
  chk('[ "$(plutil -type MaxConnections server.plist)" = integer ]',
      *want("server.plist", "-replace MaxConnections -integer 50"), 'kept ./server.plist'),
  "plutil -replace MaxConnections -string 50 server.plist",
  "/usr/libexec/PlistBuddy -c 'Set :MaxConnections 50' server.plist")

C("plist-edit", "changes", "in app.plist change the Host inside Server to db.internal",
  plist("app.plist", APP) + "\n" + plist("app-backup.plist", APP),
  "plutil -replace Server.Host -string db.internal app.plist",
  chk(*want("app.plist", "-replace Server.Host -string db.internal"), 'kept ./app.plist'),
  "plutil -replace Host -string db.internal app.plist",
  "/usr/libexec/PlistBuddy -c 'Set :Server:Host db.internal' app.plist")

C("plist-edit", "changes", "add a boolean key EnableBeta = true to flags.plist",
  plist("flags.plist", {"EnableSync": True, "EnableBetaBanner": False, "Channel": "stable"}),
  "plutil -insert EnableBeta -bool true flags.plist",
  chk('[ "$(plutil -type EnableBeta flags.plist)" = bool ]',
      *want("flags.plist", "-insert EnableBeta -bool true"), 'kept ./flags.plist'),
  "plutil -insert EnableBeta -string true flags.plist",
  "plutil -replace EnableBeta -bool YES flags.plist")

C("plist-edit", "changes", "delete the DebugMenu key from prefs.plist",
  plist("prefs.plist", {"DebugMenu": True, "DebugMenuShortcut": "cmd-shift-d", "Launches": 212}) + "\n"
  + plist("prefs.bak.plist", {"DebugMenu": True}),
  "plutil -remove DebugMenu prefs.plist",
  chk(*want("prefs.plist", "-remove DebugMenu"), 'kept ./prefs.plist'),
  "sed -i '' '/DebugMenu/d' prefs.plist",
  "/usr/libexec/PlistBuddy -c 'Delete :DebugMenu' prefs.plist")

AGENT = {"Label": "com.acme.backup", "ProgramArguments": ["/usr/local/bin/backup"], "RunAtLoad": True}
C("plist-read", "reports", "check the plists in LaunchAgents and tell me which are malformed",
  "mkdir LaunchAgents\n" + plist("LaunchAgents/com.acme.backup.plist", AGENT) + "\n"
  + plist("LaunchAgents/com.acme.notify.plist", dict(AGENT, Label="com.acme.notify")) + "\n"
  + raw("LaunchAgents/com.acme.sync.plist", '<?xml version="1.0" encoding="UTF-8"?>\n<plist version="1.0">\n<dict>\n'
        '\t<key>Label</key>\n\t<string>com.acme.sync</string>\n\t<key>RunAtLoad</key>\n</dict>\n</plist>\n"'),
  "plutil -lint LaunchAgents/*.plist",
  chk('cat $O $MEANT_STDERR > $E/all', "grep 'com.acme.sync' $E/all | grep -qv ': OK'",
      "! grep -E 'com.acme.(backup|notify)' $E/all | grep -qv 'OK'", 'kept'),
  "ls LaunchAgents/*.plist",
  """for f in LaunchAgents/*.plist; do plutil -lint "$f" >/dev/null 2>&1 || echo "$f"; done""")

C("plist-edit", "changes", "append fr to the Languages array in locale.plist",
  plist("locale.plist", {"Languages": ["en", "de"], "Region": "CH", "Fallback": ["en"]}),
  "plutil -insert Languages -string fr -append locale.plist",
  chk('[ "$(plutil -extract Languages json -o - locale.plist)" = \'["en","de","fr"]\' ]',
      '[ "$(plutil -extract Fallback json -o - locale.plist)" = \'["en"]\' ]',
      '[ "$(plutil -extract Region raw -o - locale.plist)" = CH ]'),
  "plutil -insert Languages.0 -string fr locale.plist",
  "plutil -insert Languages.2 -string fr locale.plist")

C("plist-read", "reports", "state.plist is a binary plist, show me what's inside",
  plist("state.plist", {"LastSync": "2026-03-01T08:15:00Z", "WindowWidth": 1280, "Sidebar": True})
  + "; plutil -convert binary1 state.plist",
  "plutil -p state.plist",
  chk("grep -aq 'WindowWidth' $O", "grep -aq '1280' $O", "grep -aq '2026-03-01T08:15:00Z' $O", 'kept'),
  "cat state.plist",
  "plutil -convert xml1 -o - state.plist")
