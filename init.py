import os
import re
import ast
from pathlib import Path
from typing import Set


def extract_imports_from_file(file_path: str) -> Set[str]:
    """
    从Python文件中提取导入的库名
    """
    imports = set()

    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()

        # 使用AST解析Python代码
        try:
            tree = ast.parse(content)
            for node in ast.walk(tree):
                # 处理 import xxx
                if isinstance(node, ast.Import):
                    for alias in node.names:
                        # 获取顶级模块名
                        module_name = alias.name.split('.')[0]
                        imports.add(module_name)

                # 处理 from xxx import yyy
                elif isinstance(node, ast.ImportFrom):
                    if node.module:
                        # 获取顶级模块名
                        module_name = node.module.split('.')[0]
                        imports.add(module_name)
        except SyntaxError:
            # 如果AST解析失败，使用正则表达式作为备选方案
            imports.update(extract_imports_regex(content))

    except Exception as e:
        print(f"读取文件 {file_path} 时出错: {e}")

    return imports


def extract_imports_regex(content: str) -> Set[str]:
    """
    使用正则表达式提取导入的库名（备用方案）
    """
    imports = set()

    # 匹配 import xxx
    import_pattern = r'^import\s+([a-zA-Z_][a-zA-Z0-9_]*)'
    # 匹配 from xxx import yyy
    from_pattern = r'^from\s+([a-zA-Z_][a-zA-Z0-9_.]*)\s+import'

    for line in content.split('\n'):
        # 去除注释
        if '#' in line:
            line = line[:line.index('#')]

        # 匹配 import
        import_match = re.match(import_pattern, line.strip())
        if import_match:
            module_name = import_match.group(1).split('.')[0]
            imports.add(module_name)
            continue

        # 匹配 from import
        from_match = re.match(from_pattern, line.strip())
        if from_match:
            module_name = from_match.group(1).split('.')[0]
            imports.add(module_name)

    return imports


def filter_standard_libs(imports: Set[str]) -> Set[str]:
    """
    过滤掉Python标准库
    """
    # Python标准库列表（常见部分）
    standard_libs = {
        'abc', 'aifc', 'argparse', 'array', 'ast', 'asynchat', 'asyncio',
        'asyncore', 'atexit', 'audioop', 'base64', 'bdb', 'binascii', 'binhex',
        'bisect', 'builtins', 'bz2', 'calendar', 'cgi', 'cgitb', 'chunk',
        'cmath', 'cmd', 'code', 'codecs', 'codeop', 'collections', 'colorsys',
        'compileall', 'concurrent', 'configparser', 'contextlib', 'copy',
        'copyreg', 'cProfile', 'crypt', 'csv', 'ctypes', 'curses', 'datetime',
        'dbm', 'decimal', 'difflib', 'dis', 'distutils', 'doctest', 'email',
        'encodings', 'ensurepip', 'enum', 'errno', 'faulthandler', 'fcntl',
        'filecmp', 'fileinput', 'fnmatch', 'fractions', 'ftplib', 'functools',
        'gc', 'getopt', 'getpass', 'gettext', 'glob', 'grp', 'gzip', 'hashlib',
        'heapq', 'hmac', 'html', 'http', 'idlelib', 'imaplib', 'imghdr',
        'imp', 'importlib', 'inspect', 'io', 'ipaddress', 'itertools', 'json',
        'keyword', 'lib2to3', 'linecache', 'locale', 'logging', 'lzma',
        'mailbox', 'mailcap', 'marshal', 'math', 'mimetypes', 'mmap', 'modulefinder',
        'msilib', 'msvcrt', 'multiprocessing', 'netrc', 'nntplib', 'numbers',
        'operator', 'optparse', 'os', 'ossaudiodev', 'parser', 'pathlib',
        'pdb', 'pickle', 'pickletools', 'pipes', 'pkgutil', 'platform',
        'plistlib', 'poplib', 'posix', 'pprint', 'profile', 'pstats', 'pty',
        'pwd', 'py_compile', 'pyclbr', 'pydoc', 'queue', 'quopri', 'random',
        're', 'readline', 'reprlib', 'resource', 'rlcompleter', 'runpy',
        'sched', 'secrets', 'select', 'selectors', 'shelve', 'shlex', 'shutil',
        'signal', 'site', 'smtpd', 'smtplib', 'sndhdr', 'socket', 'socketserver',
        'spwd', 'sqlite3', 'ssl', 'stat', 'statistics', 'string', 'stringprep',
        'struct', 'subprocess', 'sunau', 'symbol', 'symtable', 'sys', 'sysconfig',
        'syslog', 'tabnanny', 'tarfile', 'telnetlib', 'tempfile', 'termios',
        'test', 'textwrap', 'threading', 'time', 'timeit', 'tkinter', 'token',
        'tokenize', 'trace', 'traceback', 'tracemalloc', 'tty', 'turtle',
        'turtledemo', 'types', 'typing', 'unicodedata', 'unittest', 'urllib',
        'uu', 'uuid', 'venv', 'warnings', 'wave', 'weakref', 'webbrowser',
        'winreg', 'winsound', 'wsgiref', 'xdrlib', 'xml', 'xmlrpc', 'zipapp',
        'zipfile', 'zipimport', 'zlib', '__future__', '__main__'
    }

    # 过滤掉标准库和内置模块
    filtered_imports = {imp for imp in imports if imp not in standard_libs and not imp.startswith('_')}

    return filtered_imports


def generate_requirements(folder_path: str, output_file: str = 'requirements.txt'):
    """
    主函数：扫描文件夹下所有py文件，生成requirements.txt
    """
    folder = Path(folder_path)

    if not folder.exists():
        print(f"错误：路径 '{folder_path}' 不存在")
        return False

    if not folder.is_dir():
        print(f"错误：'{folder_path}' 不是一个文件夹")
        return False

    # 收集所有导入的库
    all_imports = set()
    py_files = list(folder.rglob('*.py'))

    if not py_files:
        print(f"在 '{folder_path}' 中没有找到Python文件")
        return False

    print(f"找到 {len(py_files)} 个Python文件")

    for py_file in py_files:
        print(f"正在扫描: {py_file.relative_to(folder)}")
        imports = extract_imports_from_file(str(py_file))
        all_imports.update(imports)

    # 过滤标准库
    third_party_libs = filter_standard_libs(all_imports)

    if not third_party_libs:
        print("没有发现第三方库依赖")
        return False

    # 生成requirements.txt文件
    output_path = folder / output_file

    # 按照字母顺序排序
    sorted_libs = sorted(third_party_libs)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write("# Auto-generated requirements.txt\n")
        f.write("# 使用 pip install -r requirements.txt 一键安装\n\n")
        for lib in sorted_libs:
            f.write(f"{lib}\n")

    print(f"\n✓ 成功生成 {output_path}")
    print(f"✓ 共找到 {len(sorted_libs)} 个第三方库依赖：")
    for lib in sorted_libs:
        print(f"  - {lib}")

    return True


def main():
    """
    主程序入口
    """
    print("=" * 50)
    print("Python依赖库扫描工具")
    print("=" * 50)

    # 获取用户输入的文件夹路径
    folder_path = input("\n请输入要扫描的文件夹路径: ").strip()

    # 去除可能的引号
    folder_path = folder_path.strip('"').strip("'")

    # 可以选择输出文件名
    output_file = input("请输入输出文件名（直接回车使用默认 requirements.txt）: ").strip()
    if not output_file:
        output_file = "requirements.txt"

    print("\n开始扫描...\n")

    # 执行扫描和生成
    success = generate_requirements(folder_path, output_file)

    if success:
        print("\n" + "=" * 50)
        print("扫描完成！")
        print(f"使用以下命令安装所有依赖：")
        print(f"pip install -r {output_file}")
        print("=" * 50)
    else:
        print("\n扫描失败，请检查路径是否正确。")


if __name__ == "__main__":
    main()