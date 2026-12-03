"""Build a Windows x64 portable ZIP. Run with the build virtualenv's Python."""
import ctypes
import hashlib
import importlib.metadata
from pathlib import Path
import shutil
import subprocess
import sys
import tkinter
import zipfile

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import app


def main():
    if sys.platform != 'win32' or ctypes.sizeof(ctypes.c_void_p) != 8:
        raise SystemExit('Build using 64-bit Python on Windows.')
    dist = ROOT / 'dist'
    work = ROOT / 'build'
    dist.mkdir(exist_ok=True)
    work.mkdir(exist_ok=True)
    subprocess.run([
        sys.executable, '-m', 'PyInstaller', '--noconfirm', '--clean',
        '--onefile', '--windowed', '--noupx', '--name', 'TypeTextHelper',
        '--distpath', str(dist), '--workpath', str(work / 'pyinstaller'),
        '--specpath', str(work), str(ROOT / 'app.py')
    ], cwd=ROOT, check=True)
    stage = work / f'TypeTextHelper-{app.VERSION}-windows-x64'
    stage.mkdir(exist_ok=True)
    shutil.copy2(dist / 'TypeTextHelper.exe', stage / 'TypeTextHelper.exe')
    for name in ('LICENSE', 'README.md', 'CHANGELOG.md', 'CONTRIBUTING.md'):
        shutil.copy2(ROOT / name, stage / name)
    (stage / 'docs').mkdir(exist_ok=True)
    for name in ('QUICKSTART.md', 'COMPATIBILITY.md'):
        shutil.copy2(ROOT / 'docs' / name, stage / 'docs' / name)
    (stage / 'examples').mkdir(exist_ok=True)
    shutil.copy2(ROOT / 'examples/sample.txt', stage / 'examples/sample.txt')
    shutil.copy2(ROOT / 'examples/input-playground.html', stage / 'examples/input-playground.html')
    (stage / '先看这里.txt').write_text(
        f'逐字输入助手 {app.VERSION} 网页通用测试版\n\n'
        '解压整个压缩包，双击 TypeTextHelper.exe，不需要安装 Python。\n'
        '1. 点击“本机自检”→“测试输入”，确认通过。\n'
        '2. 选择自己的 TXT 文稿，或把文字粘贴到程序预览框。\n'
        '3. 点击目标输入框，按 Ctrl+Alt+J 后松开所有键。\n'
        '4. 默认输入全文。如需试用，可勾选“仅测试前 10 个字”。\n'
        '5. Ctrl+Alt+J 或 Esc 暂停，点回输入末尾后 Ctrl+Alt+J 继续。\n'
        '6. 重置进度或修改文稿会从头输入，注意避免重复。\n\n'
        '测试版：不保证所有网页兼容，不自动提交。\n'
        '单行模式换行转空格；多行／富文本模式用 Shift+Enter 保留段落。\n'
        '多行模式先用短文本验证目标应用的换行行为。请按目标系统要求使用。\n'
        '输入时不要切换窗口或标签页；请只启动一个本工具窗口。\n'
        '本包没有个人文稿，示例文字是虚构测试内容。\n', encoding='utf-8')
    licenses = stage / 'LICENSES'
    licenses.mkdir(exist_ok=True)
    python_license = Path(sys.base_prefix) / 'LICENSE.txt'
    if not python_license.is_file():
        raise SystemExit('Missing Python license; do not redistribute this build.')
    shutil.copy2(python_license, licenses / 'Python-LICENSE.txt')
    metadata = importlib.metadata.distribution('pyinstaller')
    copying = next((p for p in metadata.files if str(p).endswith('COPYING.txt')), None)
    if copying is None:
        raise SystemExit('Missing PyInstaller COPYING.txt.')
    shutil.copy2(metadata.locate_file(copying), licenses / 'PyInstaller-COPYING.txt')
    tcl_root = Path(tkinter.Tcl().eval('info library')).parent
    tk_license = next(iter(tcl_root.glob('tk*/license.terms')), None)
    if tk_license is None:
        raise SystemExit('Missing Tcl/Tk license terms; do not redistribute this build.')
    shutil.copy2(tk_license, licenses / 'Tcl-Tk-license.terms')
    (licenses / 'NOTICE.txt').write_text(
        'Application source: MIT, see ../LICENSE.\n'
        f'Bundled Python runtime: {sys.version.split()[0]}, see Python-LICENSE.txt.\n'
        f'PyInstaller bootloader: {metadata.version}, see PyInstaller-COPYING.txt '
        '(including bootloader exception).\n'
        'Bundled Tcl/Tk: see Tcl-Tk-license.terms and Python-LICENSE.txt.\n', encoding='utf-8')
    archive = dist / f'TypeTextHelper-{app.VERSION}-windows-x64.zip'
    # Explicit allowlist prevents drafts/logs/old build files from entering ZIP.
    allowed = ['TypeTextHelper.exe', '先看这里.txt', 'LICENSE', 'README.md',
               'CHANGELOG.md', 'CONTRIBUTING.md', 'docs/QUICKSTART.md', 'docs/COMPATIBILITY.md',
               'examples/sample.txt', 'examples/input-playground.html', 'LICENSES/NOTICE.txt',
               'LICENSES/Python-LICENSE.txt', 'LICENSES/PyInstaller-COPYING.txt',
               'LICENSES/Tcl-Tk-license.terms']
    with zipfile.ZipFile(archive, 'w', zipfile.ZIP_DEFLATED) as out:
        for name in allowed:
            out.write(stage / name, f'{stage.name}/{name}')
    print(archive)
    (dist / 'SHA256SUMS.txt').write_text(
        f'{hashlib.sha256(archive.read_bytes()).hexdigest()}  {archive.name}\n', encoding='ascii')


if __name__ == '__main__':
    main()
