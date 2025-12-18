import shutil
import subprocess
from ntils.cli_decorators import cli_command


def __encode_puml(puml: str) -> str:
    """
    Code pompé dans la fonction deflate_and_encode de la lib plantuml https://github.com/dougn/python-plantuml/blob/master/plantuml.py
    """
    import base64
    import string
    import zlib

    plantuml_alphabet = string.digits + string.ascii_uppercase + string.ascii_lowercase + '-_'
    base64_alphabet = string.ascii_uppercase + string.ascii_lowercase + string.digits + '+/'
    b64_to_plantuml = bytes.maketrans(base64_alphabet.encode('utf-8'), plantuml_alphabet.encode('utf-8'))

    zlibbed_str = zlib.compress(puml.encode('utf-8'))
    compressed_string = zlibbed_str[2:-4]
    return base64.b64encode(compressed_string).translate(b64_to_plantuml).decode('utf-8')


@cli_command
def puml2svg(puml_path: str, dst_path: str | None = None) -> str:
    """Convert PlantUML file to SVG using Java PlantUML."""
    JAVA_PATH = r"C:\dev\.tools\java\jdk-24_windows-x64_bin\jdk-24.0.1\bin\java.exe"
    PLANTUML_JAR_PATH = r"C:\dev\.tools\PlantUML\plantuml-1.2025.2.jar"
    if dst_path is None:
        dst_path = puml_path + '.svg'

    cmd_line = f"{JAVA_PATH} -jar {PLANTUML_JAR_PATH} -tsvg {puml_path}"
    subprocess.run(cmd_line.split(" "), check=True)

    res_file = puml_path.replace('.puml', '.svg')

    shutil.move(res_file, dst_path)


def puml2svg_web(puml_path: str, dst_path: str | None = None) -> str:
    """
    Lit le fichier .puml, le rend via PlantUML server, et écrit un .svg à côté.
    """
    import requests

    with open(puml_path, 'r', encoding='utf-8') as f:
        puml_code = f.read()

    encoded = __encode_puml(puml_code)
    SERVER_URL = "https://www.plantuml.com/plantuml/svg"
    url = f"{SERVER_URL}/{encoded}"
    resp = requests.get(url, verify=False, timeout=30)
    resp.raise_for_status()

    if dst_path is None:
        dst_path = puml_path + '.svg'

    with open(dst_path, 'wb') as out:
        out.write(resp.content)
    print(f"Generated: {dst_path}")
    return dst_path


@cli_command
def svg2png(svg_path: str, dst_path: str | None = None) -> str:
    """Convert SVG file to PNG using Inkscape."""
    if dst_path is None:
        dst_path = svg_path.replace('.svg', '.png')
    INKSKAPE_PATH = r"C:\Program Files\Inkscape\bin\inkscape.exe"
    cmd_line = f"{INKSKAPE_PATH} {svg_path} -o {dst_path}"
    subprocess.run(cmd_line.split(" "), check=True)

    print(f"Converted: {dst_path}")
    return dst_path


def __dot2(dot_path: str, format: str, dst_path: str | None = None) -> str:
    if dst_path is None:
        dst_path = f'{dot_path}.{format}'

    cmd = f"dot.exe -T{format} -o{dst_path} {dot_path}"
    print(f"\nGenerate {format} file with command:\n{cmd}")
    subprocess.run(cmd.split(" "), check=True)

    print(f"Converted: {dst_path}")
    return dst_path


@cli_command
def dot2svg(dot_path: str, dst_path: str | None = None) -> str:
    """Convert DOT file to SVG using Graphviz."""
    return __dot2(dot_path, "svg", dst_path)


@cli_command
def dot2png(dot_path: str, dst_path: str | None = None) -> str:
    """Convert DOT file to PNG using Graphviz."""
    return __dot2(dot_path, "png", dst_path)

