
# src/ntils/__init__.py

from . import plots  # allows `from ntils import plots`
from .plots import MySuperPlot, CombinedPlot, TwinXPlot  # allows `from ntils.plots import CombinedPlot`

from . import csv_utils # allows `from ntils import csv_utils`
from .csv_utils import load_csv_file  # allows `from ntils.csv_utils import load_csv_file`

from . import log4d_utils # allows `from ntils import log4d_utils`
from .log4d_utils import convert_to_csv  # allows `from ntils.log4d_utils import convert_to_csv`

from . import graphviz_generator # allows `from ntils import graphviz_generator`
from .graphviz_generator import Graphviz  # allows `from ntils.graphviz_generator import Graphviz`

from . import graphviz_generator_2
from .graphviz_generator_2 import DiGraph, SubGraph, Node

from . import render
from .render import dot2svg, puml2svg, svg2png

from . import csproj_utils
from .csproj_utils import dotnet_build, run_exe, get_exe_path

from . import git
from .git import checkout, get_branches_at_commit, get_current_branch, get_current_commit_sha

from . import file_utils
from .file_utils import watch_file_changes, compute_folder_crc32, compare_crc32