#!/usr/bin/env python
# -*- coding: utf-8 -*-

import re
import json
import sys
import os


class RequirementConverter:
    def __init__(self, mapping_file=None):
        # 加载映射表
        if mapping_file and os.path.exists(mapping_file):
            with open(mapping_file, 'r', encoding='utf-8') as f:
                self.mapping = json.load(f)
        else:
            self.mapping = self.get_default_mapping()

    def get_default_mapping(self):
        """默认映射表"""
        return {
            'PIL': 'pillow',
            'cv2': 'opencv-python',
            'sklearn': 'scikit-learn',
            'ot': 'POT',
            'bs4': 'beautifulsoup4',
            'BeautifulSoup': 'beautifulsoup4',
            'MySQLdb': 'mysqlclient',
            'cPickle': 'pickle5',
            'Image': 'pillow',
            'yaml': 'pyyaml',
            'psycopg2': 'psycopg2-binary',
            'jwt': 'pyjwt',
            'OpenSSL': 'pyopenssl',
        }

    def extract_imports_from_code(self, code_content):
        """从代码中提取导入的模块名"""
        imports = set()

        # 匹配 import xxx
        pattern1 = re.compile(r'^\s*import\s+(\w+)', re.MULTILINE)
        for match in pattern1.finditer(code_content):
            module = match.group(1)
            imports.add(module.split('.')[0])

        # 匹配 from xxx import yyy
        pattern2 = re.compile(r'^\s*from\s+(\w+)', re.MULTILINE)
        for match in pattern2.finditer(code_content):
            module = match.group(1)
            imports.add(module.split('.')[0])

        return imports

    def convert_import_to_package(self, import_name):
        """将导入名转换为包名"""
        if import_name in self.mapping:
            return self.mapping[import_name]

        if import_name.startswith('sklearn'):
            return 'scikit-learn'

        if import_name == 'ot':
            return 'POT'

        return import_name.lower()

    def parse_requirements(self, req_file):
        """解析现有的requirements.txt"""
        packages = {}

        if not os.path.exists(req_file):
            return packages

        with open(req_file, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if not line or line.startswith('#'):
                    continue

                match = re.match(r'^([a-zA-Z0-9_\-]+)([=<>!~]+.*)?$', line)
                if match:
                    pkg_name = match.group(1)
                    version = match.group(2) if match.group(2) else ''
                    packages[pkg_name] = version

        return packages

    def convert_requirements(self, input_file, output_file=None, code_dir=None):
        """转换requirements.txt"""

        existing_packages = self.parse_requirements(input_file)

        if code_dir and os.path.exists(code_dir):
            print(f"正在分析 {code_dir} 中的代码...")
            code_imports = set()

            for root, dirs, files in os.walk(code_dir):
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        try:
                            with open(file_path, 'r', encoding='utf-8') as f:
                                content = f.read()
                                imports = self.extract_imports_from_code(content)
                                code_imports.update(imports)
                        except Exception as e:
                            print(f"  警告: 无法读取 {file_path}: {e}")

            print(f"  发现导入: {', '.join(code_imports)}")

            for imp in code_imports:
                pkg_name = self.convert_import_to_package(imp)
                if pkg_name not in existing_packages:
                    existing_packages[pkg_name] = ''

        if output_file is None:
            output_file = input_file.replace('.txt', '_converted.txt')

        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# 自动转换后的requirements.txt\n")
            f.write("# 原始文件: {}\n\n".format(input_file))

            for pkg_name, version in sorted(existing_packages.items()):
                if version:
                    f.write(f"{pkg_name}{version}\n")
                else:
                    f.write(f"{pkg_name}\n")

        print(f"\n✓ 转换完成！输出文件: {output_file}")
        return output_file

    def generate_install_script(self, req_file, output_script='install_packages.bat'):
        """生成安装脚本"""
        packages = self.parse_requirements(req_file)

        with open(output_script, 'w', encoding='utf-8') as f:
            f.write("@echo off\n")
            f.write("echo 正在安装Python包...\n")
            f.write("echo.\n\n")

            for pkg_name, version in packages.items():
                install_cmd = f"H:\\PythonPortable\\python.exe -m pip install {pkg_name}{version}"
                f.write(f"echo 安装 {pkg_name}...\n")
                f.write(f"{install_cmd}\n")
                f.write("if errorlevel 1 (\n")
                f.write(f"    echo 警告: {pkg_name} 安装失败\n")
                f.write(")\n")
                f.write("echo.\n\n")

            f.write("echo 所有包安装完成！\n")
            f.write("pause\n")

        print(f"✓ 生成安装脚本: {output_script}")


def main():
    if len(sys.argv) < 2:
        print("用法:")
        print("  1. 转换requirements.txt: python convert_requirements.py requirements.txt")
        print("  2. 从代码分析: python convert_requirements.py --code-dir ./myproject")
        sys.exit(1)

    # 使用当前目录下的mapping文件
    mapping_path = os.path.join(os.path.dirname(__file__), 'package_mapping.json')
    converter = RequirementConverter(mapping_path)

    code_dir = None
    req_file = None

    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == '--code-dir' and i + 1 < len(sys.argv):
            code_dir = sys.argv[i + 1]
            i += 2
        else:
            req_file = sys.argv[i]
            i += 1

    if req_file and os.path.exists(req_file):
        output = converter.convert_requirements(req_file, code_dir=code_dir)
        converter.generate_install_script(output)
    elif code_dir:
        temp_req = 'temp_requirements.txt'
        with open(temp_req, 'w') as f:
            f.write("# 自动生成\n")
        converter.convert_requirements(temp_req, code_dir=code_dir)
        os.remove(temp_req)
    else:
        print("错误: 找不到requirements.txt文件")


if __name__ == '__main__':
    main()