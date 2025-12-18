import dataclasses


def generate_attributes_list(attributes: dict[str, str | None]) -> str:
    attrs: list[str|None] = [f'{key}="{val}"' for key, val in attributes.items() if val is not None]
    # attrs: list[str] = [a for a in attrs if a is not None]
    if len(attrs) == 0:
        return ''
    else:
        return f" [{', '.join(attrs)}]"
    
def get_first_non_none_value(*args):
    for arg in args:
        if arg is not None:
            return arg
    return None

class Node:
    @staticmethod
    def clean(name: str) -> str:
        name = name.replace("\n", "\\n")
        return name

    def __init__(self, name: str, fillcolor:str|None=None, fontcolor:str|None=None, shape:str|None=None):
        self.name = self.clean(name)
        self.rendered_name = f'"{self.name}"'
        self.connections: list["Node"] = []
        self.attributes: dict[str, str | None] = {
            "fillcolor": fillcolor,
            "fontcolor": fontcolor,
            "shape": shape,
        }

    def add_connection(self, connection: "Node"):
        self.connections.append(connection)

    def add_connections(self, nodes: list["Node"]):
        self.connections += nodes

    # supports Node or list[Node]
    def __rshift__(self, other: "Node|list[Node]") -> "Node|list[Node]":
        if isinstance(other, list):
            self.add_connections(other)
            return other

        if isinstance(other, Node):
            self.add_connection(other)
            return other

        raise TypeError(f"Unsupported type for 'other': {type(other)}")

    def generate_definition(self, default_shape: str|None = None) -> str:
        attrs = self.attributes.copy()
        attrs["shape"] = get_first_non_none_value(attrs["shape"], default_shape)
        attrs = generate_attributes_list(attrs)
        return f"\t\t{self.rendered_name}{attrs}\n"

    def generate_connections(self):
        res = ""
        for i, node in enumerate(self.connections):
            res += f"\t{self.rendered_name} -> {node.rendered_name}"
            if len(self.connections) > 1:
                res += f" [label={i+1}]"
            res += "\n"

        if len(res) > 0:
            res += "\n"
        return res


class SubGraph:
    @staticmethod
    def clean(name: str) -> str:
        name = name.replace(".", "_")
        name = name.replace("\n", "_")
        return name

    def __init__(self, name, nodes: list["Node"], fillcolor: str|None=None, fontcolor: str|None=None, default_shape: str|None = None):
        self.script_name = self.clean(name)
        self.rendered_name = f'"{name}"'
        self.nodes = nodes + []
        self.fillcolor = fillcolor
        self.fontcolor = fontcolor
        self.default_shape: str|None = default_shape

    def generate(self, default_shape:str|None = None) -> str:
        res = f"\tsubgraph cluster_{self.script_name} {{\n"
        res += f"\t\tstyle=filled;\n"
        res += f"\t\tcolor=lightgrey;\n"
        res += f"\t\tnode [style=filled,color=white];\n"
        res += f"\t\tlabel = {self.rendered_name};\n"
        res += f"\t\t\n"

        default_shape = get_first_non_none_value(self.default_shape, default_shape)
        for node in self.nodes:
            res += node.generate_definition(default_shape)

        res += "\t}\n\n"
        return res


class DiGraph:
    def __init__(self, default_shape=None):
        self.nodes = []
        self.subgraphs = []
        self.default_shape: str|None = default_shape

    def add_node(self, node: Node):
        self.nodes.append(node)

    def add_subgraph(self, subgraph: SubGraph):
        self.subgraphs.append(subgraph)

    def generate(self):
        res = "digraph {\n"
        res += "\n"
        for subgraph in self.subgraphs:
            res += subgraph.generate(default_shape=self.default_shape)

        for subgraph in self.subgraphs:
            for node in subgraph.nodes:
                res += node.generate_connections()

        res += "}\n"
        return res