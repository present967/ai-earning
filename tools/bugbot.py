#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
bugbot.py -- 通用 bug 扫描 + 安全自动修复机器人
用法:
  python3 bugbot.py <项目目录> [-o 报告.md] [--fix]
  python3 bugbot.py ~/workspace/qnx-hackathon -o report.md --fix
  python3 bugbot.py ~/workspace/a ~/workspace/b -o all.md --format json
只做: 语法检查 / 运行已有测试 / 静态扫描 / 安全自动修复 / 出报告。
不做: 改逻辑、删代码、提交、发版。改逻辑只报告、不自动改。
退出码: 0=无高危问题, 1=发现高危问题, 2=用法/扫描错误。
"""
import argparse, ast, hashlib, json, os, re, shutil, subprocess, sys
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

SKIP_DIRS = {".git", ".hg", ".svn", "__pycache__", "node_modules", ".venv",
              "venv", "dist", "build", ".tox", ".pytest_cache", "coverage",
              ".idea", ".vscode"}
SKIP_FILES = {"bugbot.py"}
PY_EXT, JS_EXT = {".py"}, {".js", ".mjs", ".cjs", ".jsx", ".ts", ".tsx"}
SCAN_EXT = PY_EXT | JS_EXT | {".html", ".htm"}
TYPO = {"improt": "import", "pritn": "print", "retrun": "return",
        "excep": "except", "fucntion": "function", "funtion": "function",
        "cosnt": "const", "lenght": "length", "widht": "width",
        "recieve": "receive", "seperate": "separate", "occured": "occurred"}
KNOWN_MOD = ["os", "sys", "json", "re", "math", "datetime", "pathlib",
             "collections", "typing", "subprocess", "shutil", "time"]
SECRET_RE = [
    (r"(?i)(password|passwd|api[_-]?key|secret|access[_-]?token)\s*[:=]\s*['\"][^'\"\n]{8,}['\"]", "硬编码密钥/口令"),
    (r"AKIA[0-9A-Z]{16}", "疑似 AWS Access Key"),
    (r"-----BEGIN (RSA |EC |OPENSSH )?PRIVATE KEY-----", "硬编码私钥"),
    (r"(?i)sk-[A-Za-z0-9]{20,}", "疑似 API Key (sk-)"),
]
TODO_RE = re.compile(r"\b(TODO|FIXME|XXX|HACK)\b\s*:?\s*(.*)")
BUILTINS = set(dir(__builtins__)) | {"self", "cls", "__name__", "__file__"}

@dataclass
class Issue:
    file: str; line: int; kind: str; msg: str; severity: str  # 高/中/低
    def key(self):
        return {"高": 0, "中": 1, "低": 2}[self.severity]
    def to_dict(self):
        return {"file": self.file, "line": self.line, "kind": self.kind,
                "message": self.msg, "severity": self.severity}

@dataclass
class ProjectResult:
    root: Path; files: list = field(default_factory=list)
    issues: list = field(default_factory=list)
    fixes: list = field(default_factory=list)
    syntax_ok: int = 0; syntax_fail: int = 0
    tests: list = field(default_factory=list)  # {runner,ok,note,output}
    notes: list = field(default_factory=list)
    def add(self, f, line, kind, msg, sev):
        self.issues.append(Issue(str(f), int(line or 1), kind, msg, sev))

def run(cmd, cwd, timeout=120):
    try:
        p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True,
                           timeout=timeout, env={**os.environ, "PYTHONUNBUFFERED": "1"})
        return p.returncode, (p.stdout + p.stderr)[-4000:]
    except FileNotFoundError:
        return -1, f"未找到命令: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return -2, f"超时({timeout}s): {' '.join(cmd)}"

def tool_ver(name):
    return shutil.which(name) or "未安装"

def iter_files(root):
    out = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or p.name in SKIP_FILES: continue
        if any(part in SKIP_DIRS for part in p.parts): continue
        if p.suffix.lower() in SCAN_EXT: out.append(p)
    return out

# ---------- 1. 语法检查 ----------
def check_syntax(res):
    for p in res.files:
        rel = p.relative_to(res.root)
        if p.suffix == ".py":
            # 要求: Python 用 py_compile
            import py_compile, tempfile
            tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".pyc"); tmp.close()
            try:
                py_compile.compile(str(p), cfile=tmp.name, doraise=True); res.syntax_ok += 1
            except py_compile.PyCompileError as e:
                res.syntax_fail += 1
                m = re.search(r"line (\d+)", str(e)); ln = int(m.group(1)) if m else 1
                res.add(rel, ln, "语法错误", f"py_compile 失败: {e.msg if hasattr(e,'msg') else e}", "高")
            finally:
                Path(tmp.name).unlink(missing_ok=True)
        elif p.suffix.lower() in {".js", ".mjs", ".cjs"} and tool_ver("node") != "未安装":
            rc, out = run(["node", "--check", str(p)], res.root, 30)
            if rc == 0: res.syntax_ok += 1
            else:
                res.syntax_fail += 1
                m = re.search(r":(\d+)", out); ln = int(m.group(1)) if m else 1
                res.add(rel, ln, "语法错误", f"node --check 失败: {out.strip().splitlines()[-1][:300] if out.strip() else ''}", "高")
        elif p.suffix.lower() in {".ts", ".tsx"}:
            res.notes.append(f"{rel}: TS 文件未做 node --check, 如有 tsc 可另行检查")
        elif p.suffix.lower() in {".html", ".htm"}:
            t = p.read_text(errors="ignore")
            for tag in ("html", "body"):
                if f"<{tag}" in t and f"</{tag}>" not in t:
                    res.add(rel, 1, "HTML结构", f"缺少 </{tag}>", "中")

# ---------- 2. 运行已有测试 ----------
def run_tests(res, timeout):
    root = res.root
    py_tests = list(root.rglob("test_*.py")) or list(root.rglob("*_test.py")) or (root / "tests").exists()
    pkg = root / "package.json"; has_pkg = pkg.exists()
    ran = False
    if py_tests:
        ran = True
        if tool_ver("pytest") != "未安装" or shutil.which("pytest"):
            rc, out = run([sys.executable, "-m", "pytest", "-q"], root, timeout)
            runner = "pytest"
        else:
            rc, out = run([sys.executable, "-m", "unittest", "discover", "-s", "tests", "-v"], root, timeout)
            runner = "unittest(discover tests)"
            if rc != 0 and "No tests" in out:
                rc, out = run([sys.executable, "-m", "unittest", "discover", "-s", ".", "-p", "test_*.py"], root, timeout)
        res.tests.append({"runner": runner, "ok": rc == 0, "note": f"退出码 {rc}", "output": out[-2000:]})
    if has_pkg:
        try:
            scripts = json.loads(pkg.read_text(errors="ignore")).get("scripts", {})
        except Exception: scripts = {}
        if "test" in scripts:
            ran = True
            rc, out = run(["npm", "test", "--silent"], root, timeout) if tool_ver("npm") != "未安装" else (-1, "未安装 npm")
            res.tests.append({"runner": "npm test", "ok": rc == 0, "note": f"退出码 {rc}", "output": out[-2000:]})
        elif list(root.rglob("*.test.js")) or list(root.rglob("test/*.js")):
            ran = True
            rc, out = run(["node", "--test"], root, timeout) if tool_ver("node") != "未安装" else (-1, "未安装 node")
            res.tests.append({"runner": "node --test", "ok": rc == 0, "note": f"退出码 {rc}", "output": out[-2000:]})
    if not ran:
        res.notes.append("未发现可运行的测试(pytest/unittest/npm test/node --test),已跳过并注明")

# ---------- 3. 静态扫描 ----------
class PyVisitor(ast.NodeVisitor):
    def __init__(self, res, rel, text):
        self.res, self.rel, self.text = res, rel, text
        self.defined, self.used, self.none_vars, self.list_len, self.opens = set(), set(), set(), {}, []
        self.in_with = 0; self.close_vars = set()
    def _store(self, n):
        if isinstance(n, ast.Name): self.defined.add(n.id)
        elif isinstance(n, (ast.Tuple, ast.List)):
            for e in n.elts: self._store(e)
    def visit_Import(self, n):
        for a in n.names: self.defined.add((a.asname or a.name).split(".")[0])
        self.generic_visit(n)
    def visit_ImportFrom(self, n):
        for a in n.names: self.defined.add(a.asname or a.name)
        self.generic_visit(n)
    def visit_FunctionDef(self, n):
        self.defined.add(n.name)
        for a in n.args.args + n.args.kwonlyargs: self.defined.add(a.arg)
        if n.args.vararg: self.defined.add(n.args.vararg.arg)
        if n.args.kwarg: self.defined.add(n.args.kwarg.arg)
        for d in n.args.defaults:
            if isinstance(d, (ast.List, ast.Dict, ast.Set)):
                self.res.add(self.rel, n.lineno, "可变默认参数", f"函数 {n.name} 默认参数用了可变对象,调用间会共享", "中")
        self.generic_visit(n)
    visit_AsyncFunctionDef = visit_FunctionDef
    def visit_ClassDef(self, n): self.defined.add(n.name); self.generic_visit(n)
    def visit_Name(self, n):
        if isinstance(n.ctx, ast.Store): self.defined.add(n.id)
        elif isinstance(n.ctx, ast.Load): self.used.add(n.id)
        self.generic_visit(n)
    def visit_Assign(self, n):
        if isinstance(n.value, ast.Constant) and n.value.value is None:
            for t in n.targets:
                if isinstance(t, ast.Name): self.none_vars.add(t.id)
        if isinstance(n.value, (ast.List, ast.Tuple)):
            for t in n.targets:
                if isinstance(t, ast.Name): self.list_len[t.id] = len(n.value.elts)
        if isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") == "open":
            for t in n.targets:
                if isinstance(t, ast.Name): self.opens.append((t.id, n.lineno, self.in_with))
        self.generic_visit(n)
    def visit_With(self, n): self.in_with += 1; self.generic_visit(n); self.in_with -= 1
    def visit_Call(self, n):
        if isinstance(n.func, ast.Name) and n.func.id in ("eval", "exec"):
            self.res.add(self.rel, n.lineno, "危险调用", f"使用了 {n.func.id}(),存在代码注入风险", "高")
        if isinstance(n.func, ast.Attribute) and n.func.attr == "close" and isinstance(n.func.value, ast.Name):
            self.close_vars.add(n.func.value.id)
        self.generic_visit(n)
    def visit_Attribute(self, n):
        if isinstance(n.value, ast.Name) and n.value.id in self.none_vars:
            self.res.add(self.rel, n.lineno, "空指针/None 解引用", f"变量 {n.value.id} 已赋 None,又访问 .{n.attr}", "高")
        self.generic_visit(n)
    def visit_Subscript(self, n):
        if isinstance(n.value, ast.Name) and n.value.id in self.list_len and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, int):
            ln, i = self.list_len[n.value.id], n.slice.value
            if i >= ln or i < -ln:
                self.res.add(self.rel, n.lineno, "越界访问", f"{n.value.id} 长度 {ln},却访问 [{i}]", "高")
        self.generic_visit(n)
    def visit_BinOp(self, n):
        if isinstance(n.op, (ast.Div, ast.FloorDiv, ast.Mod)) and isinstance(n.right, ast.Constant) and n.right.value == 0:
            self.res.add(self.rel, n.lineno, "除零", "除数/取模数为字面量 0", "高")
        self.generic_visit(n)
    def visit_ExceptHandler(self, n):
        if n.type is None:
            self.res.add(self.rel, n.lineno, "裸 except", "裸 except: 会吞掉 KeyboardInterrupt 等,建议 except Exception:", "中")
        self.generic_visit(n)
    def finish(self):
        for name in sorted(self.used - self.defined - BUILTINS):
            # 启发式:只报文件内完全未出现定义的裸名,可能有动态导入等误报,故为"中",不自动修
            self.res.add(self.rel, 1, "可能未定义变量", f"使用了未定义的名字 {name}(启发式检查,含误报可能,请人工核对)", "中")
        for var, ln, inw in self.opens:
            if inw == 0 and var not in self.close_vars:
                self.res.add(self.rel, ln, "资源未关闭", f"open() 赋值给 {var},未用 with 且未见 .close()", "中")

def scan_python(res, p, rel, text):
    try: tree = ast.parse(text, filename=str(p))
    except SyntaxError: return  # 语法错误已在第1步报告
    v = PyVisitor(res, rel, text); v.visit(tree); v.finish()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                if (a.asname or a.name.split(".")[0]) not in v.used:
                    res.add(rel, n.lineno, "未使用 import", f"import {a.name} 未被使用", "低")

def scan_regex(res, p, rel, text):
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        m = TODO_RE.search(line)
        if m: res.add(rel, i, "TODO/FIXME 标记", f"{m.group(1)}: {m.group(2)[:120]}", "低")
        for pat, label in SECRET_RE:
            if re.search(pat, line):
                res.add(rel, i, "硬编码密钥", f"{label},请移入环境变量/密钥管理,勿提交到仓库", "高"); break
        if p.suffix in JS_EXT:
            if re.search(r"\b(eval|Function)\s*\(", line): res.add(rel, i, "危险调用", "JS 中使用 eval/Function,存在注入风险", "高")
            if re.search(r"/\s*0(?![0-9.])|%\s*0(?![0-9.])", line): res.add(rel, i, "除零", "除数/取模数为字面量 0", "高")
            if re.search(r"=\s*open\s*\(", line): res.add(rel, i, "资源未关闭", "疑似打开资源未关闭,请核对", "中")

def scan_duplicates(res):
    blocks = {}
    for p in res.files:
        try: lines = p.read_text(errors="ignore").splitlines()
        except Exception: continue
        norm = [re.sub(r"#.*$", "", l).strip().lower() for l in lines]
        for i in range(len(norm) - 5):
            win = norm[i:i + 6]
            if sum(1 for x in win if len(x) > 3) < 6: continue
            h = hashlib.sha1("\n".join(win).encode()).hexdigest()[:10]
            blocks.setdefault(h, []).append((str(p.relative_to(res.root)), i + 1, win[0][:80]))
    for h, locs in blocks.items():
        uniq = sorted(set((f, l) for f, l, _ in locs))
        if len(uniq) > 1:
            f0, l0 = uniq[0]
            res.add(f0, l0, "重复代码片段", f"6 行以上重复代码,另见: {', '.join(f'{f}:{l}' for f, l in uniq[1:3])} (共 {len(uniq)} 处)", "低")

def scan_project(root, fix, timeout):
    res = ProjectResult(root)
    if not root.exists():
        res.notes.append(f"目录不存在: {root}"); return res
    res.files = iter_files(root)
    if not res.files: res.notes.append("未发现 .py/.js/.html 等可扫描文件")
    check_syntax(res)
    for p in res.files:
        rel = p.relative_to(root); text = p.read_text(errors="ignore")
        if p.suffix == ".py": scan_python(res, p, rel, text)
        scan_regex(res, p, rel, text)
    scan_duplicates(res); run_tests(res, timeout)
    if fix: apply_fixes(res)
    res.issues.sort(key=lambda x: (x.key(), x.file, x.line))
    return res

# ---------- 4. 安全自动修复(只修无歧义的) ----------
def apply_fixes(res):
    for p in res.files:
        try: orig = text = p.read_text(errors="ignore")
        except Exception: continue
        fixes = []
        t = re.sub(r"[ \t]+$", "", text, flags=re.M)  # 行尾空白
        if t != text: fixes.append("清除行尾空白")
        text = t
        if text and not text.endswith("\n"): text += "\n"; fixes.append("补文件末尾换行")
        if "\t" in text and p.suffix == ".py":
            text = text.expandtabs(4); fixes.append("Tab 缩进转 4 空格")
        for w, c in TYPO.items():
            nt, n = re.subn(rf"\b{w}\b", c, text)
            if n: text = nt; fixes.append(f"拼写 {w}->{c} x{n}")
        nt, n = re.subn(r"==\s*None", "is None", text); nt, n2 = re.subn(r"!=\s*None", "is not None", nt)
        if n + n2: text = nt; fixes.append(f"==/!= None 改为 is/is not None x{n+n2}")
        if p.suffix == ".py":
            nt, n = re.subn(r"(?m)^(\s*)except\s*:\s*$", r"\1except Exception:", text)
            if n: text = nt; fixes.append(f"裸 except 改为 except Exception: x{n}")
            used_mods = set(re.findall(r"\b(" + "|".join(KNOWN_MOD) + r")\.", text))
            imported = set(re.findall(r"^\s*(?:import|from)\s+([a-z_]+)", text, flags=re.M))
            missing = sorted(used_mods - imported)
            if missing:
                ins = "".join(f"import {m}\n" for m in missing)
                lines = text.splitlines(True); idx = 0
                while idx < len(lines) and (lines[idx].startswith("#!") or lines[idx].startswith("# -*-") or lines[idx].strip().startswith('"""') or lines[idx].strip().startswith("'''")): idx += 1
                lines.insert(idx, ins); text = "".join(lines); fixes.append(f"补缺失 import: {', '.join(missing)}")
        if text != orig:
            bak = p.with_suffix(p.suffix + ".bugbot.bak"); bak.write_text(orig, errors="ignore")
            p.write_text(text, errors="ignore")
            res.fixes.append(f"{p.relative_to(res.root)}: {'; '.join(fixes)} (备份 {bak.name})")

# ---------- 5. 报告 ----------
def md_report(results, fix):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    L = [f"# Bug 扫描报告\n\n生成时间: {now} | 工具: bugbot.py | Python {sys.version.split()[0]} | node: {tool_ver('node')} | pytest: {tool_ver('pytest')} | npm: {tool_ver('npm')}",
         f"\n## 总览\n\n| 项目 | 文件 | 高 | 中 | 低 | 自动修复 | 测试 |", "|---|---|---|---|---|---|---|"]
    for r in results:
        c = {s: sum(1 for i in r.issues if i.severity == s) for s in ("高", "中", "低")}
        t = "; ".join(f"{x['runner']}: {'通过' if x['ok'] else '失败'}" for x in r.tests) or "无测试/已跳过"
        L.append(f"| {r.root} | {len(r.files)} | {c['高']} | {c['中']} | {c['低']} | {len(r.fixes)} | {t} |")
    for r in results:
        L += [f"\n## 项目: {r.root}\n", f"文件数: {len(r.files)} | 语法通过: {r.syntax_ok} | 语法失败: {r.syntax_fail}"]
        for n in r.notes: L.append(f"- 说明: {n}")
        for t in r.tests:
            L += [f"\n### 测试: {t['runner']} ({'通过' if t['ok'] else '失败'}, {t['note']})", "```", t["output"][-1500:], "```"]
        L.append("\n### 问题清单(按 高>中>低,文件,行号排序)\n\n| 严重 | 文件 | 行 | 类型 | 描述 |\n|---|---|---|---|---|")
        for i in r.issues: L.append(f"| {i.severity} | {i.file} | {i.line} | {i.kind} | {i.msg} |")
        if not r.issues: L.append("| - | - | - | - | 未发现问题 |")
        L.append("\n### 自动修复\n")
        L += [f"- {f}" for f in r.fixes] or ["- 本次未做自动修复(未加 --fix,或无可安全修复项)"]
        L.append("\n> 有风险的改动(改逻辑、删代码)只报告、不自动改,请人工确认后再改。")
    return "\n".join(L) + "\n"

def main():
    ap = argparse.ArgumentParser(description="bug 修复机器人: 扫描项目目录并出报告")
    ap.add_argument("path", nargs="+", help="项目目录(可多个)")
    ap.add_argument("-o", "--output", help="报告输出文件,如 report.md")
    ap.add_argument("--format", choices=["markdown", "json"], default="markdown")
    ap.add_argument("--fix", action="store_true", help="执行安全自动修复(会写 .bugbot.bak 备份)")
    ap.add_argument("--timeout", type=int, default=120, help="单个测试命令超时秒数,默认120")
    ap.add_argument("--no-tests", action="store_true", help="跳过运行测试")
    a = ap.parse_args()
    results = []
    for p in a.path:
        r = scan_project(Path(p).expanduser(), a.fix, a.timeout)
        if a.no_tests: r.tests, r.notes = [], r.notes + ["按 --no-tests 跳过测试"]
        results.append(r)
    out = md_report(results, a.fix) if a.format == "markdown" else json.dumps(
        [{"root": str(r.root), "issues": [i.to_dict() for i in r.issues], "fixes": r.fixes,
          "tests": r.tests, "notes": r.notes} for r in results], ensure_ascii=False, indent=2)
    if a.output: Path(a.output).write_text(out, encoding="utf-8"); print(f"报告已写到 {a.output}")
    else: print(out)
    return 1 if any(i.severity == "高" for r in results for i in r.issues) else 0

if __name__ == "__main__":
    raise SystemExit(main())
