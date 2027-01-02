"""Small source trees for the tokei cases. Each is a dict of path -> content."""
from lib import wfile

A = {
    "src/main.rs": """// entry point
use std::env;

fn main() {
    let args: Vec<String> = env::args().collect();
    println!("{}", args.len());
}
""",
    "src/lib.rs": """// small math helpers
pub fn add(a: i32, b: i32) -> i32 {
    a + b
}

pub fn double(a: i32) -> i32 {
    add(a, a)
}
""",
    "scripts/deploy.py": """# deploy helper
import sys


def main():
    print("deploying", sys.argv[1:])


main()
""",
    "Cargo.toml": """[package]
name = "tide"
version = "0.3.0"
edition = "2021"
""",
    "web/app.js": """// toggles the menu
const menu = document.querySelector('#menu');
const button = document.querySelector('#toggle');

button.addEventListener('click', () => {
  menu.classList.toggle('open');
});
""",
}

A2 = {
    "src/server.js": """const http = require('http');
const routes = require('./routes/users');

http.createServer((req, res) => {
  routes.handle(req, res);
}).listen(3000);
""",
    "src/routes/users.js": """// user routes
exports.handle = (req, res) => {
  res.writeHead(200);
  res.end('users');
};
""",
    "src/vendor/lodash.js": """var _ = {};
_.identity = function (x) {
  return x;
};
_.noop = function () {};
_.first = function (a) {
  return a[0];
};
_.last = function (a) {
  return a[a.length - 1];
};
module.exports = _;
""",
    "src/public/app.min.js": "var a=1;var b=2;var c=a+b;console.log(c);\nvar d=4;\nvar e=5;\n",
    "src/styles/site.css": """body {
  margin: 0;
}
h1 {
  color: navy;
}
""",
    "tools/gen.js": """const fs = require('fs');
fs.writeFileSync('out.txt', 'x');
console.log('done');
""",
    "README.md": "# Shop\n\nSmall demo server.\n",
}

B = {
    "cmd/server/main.go": """package main

import "fmt"

// main starts the server
func main() {
	fmt.Println("listening")
}
""",
    "migrations/001_init.sql": """-- first migration
CREATE TABLE users (
  id INTEGER PRIMARY KEY,
  email TEXT NOT NULL
);
CREATE TABLE orders (
  id INTEGER PRIMARY KEY,
  user_id INTEGER
);
CREATE INDEX orders_user ON orders (user_id);
""",
    "scripts/backup.sh": """#!/bin/sh
# nightly backup
set -eu
stamp=$(date +%F)
dest="backups/$stamp"
mkdir -p "$dest"
cp data/app.db "$dest/app.db"
gzip "$dest/app.db"
find backups -mtime +30 -delete
echo "backup $stamp done"
""",
    "scripts/restore.sh": """#!/bin/sh
set -eu
src="$1"
gunzip -c "$src" > data/app.db
echo "restored $src"
echo "restart the server now"
""",
    "docs/NOTES.md": "# Notes\n\nRun the migrations first.\n",
}

C = {
    "app/models.py": """from dataclasses import dataclass


@dataclass
class Task:
    title: str
    done: bool = False
""",
    "app/views.py": """# request handlers
from .models import Task


def index():
    tasks = [Task("write tests"), Task("ship")]
    return [t.title for t in tasks]


def health():
    return "ok"
""",
    "tests/test_views.py": """from app.views import health, index


def test_index():
    assert index() == ["write tests", "ship"]


def test_health():
    assert health() == "ok"


def test_count():
    assert len(index()) == 2
""",
    "Makefile": "test:\n\tpython3 -m pytest\n",
}


def tree(files):
    return "".join(wfile(p, c) for p, c in files.items())
