import zlib
import colorsys


class Graphviz:
    def __init__(self, name, color_mode="dalton"):
        self.name = name
        self.node_dict = {}
        self.subgraph_dict = {}
        self.colors = {}
        self.node_styles_dict = {}
        self.connection_styles_dict = {}
        self.color_mode = color_mode
        self.color_salt = ""
        self.color_matches_dst_node = True

    def colorhash_full(self, txt, cmin:int=0, cmax:int=255):
        cs = hex(zlib.crc32(txt.encode())).split("0x")[1].rjust(8, "0")
        cs = cs[0:2], cs[2:4], cs[4:6]

        #cmin, cmax = 0, 255
        hmin, hmax = 0, 1
        lmin, lmax = 0.2, 0.4
        smin, smax = 0.7, 1
        h = int(cs[0], 16)*(hmax-hmin)/255 + hmin
        l = int(cs[1], 16)*(lmax-lmin)/255 + lmin
        s = int(cs[2], 16)*(smax-smin)/255 + smin

        # n = 8
        # gain = n*2*np.pi
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain
        # h = h - np.sin(gain*h)/gain

        rgb = colorsys.hls_to_rgb(h, l,s)
        rgb = [int(c*255) for c in rgb]

        # rgb = [cs[0], int(cs[0]*0.95+0.05*cs[1]), cs[1]]

        rgb = [hex(c)[2:].rjust(2, "0") for c in rgb]
        rgb = "#" + "".join(rgb)
        return rgb

    def colorhash_dalton(self, txt, cmin:int=0, cmax:int=255):
        cs = hex(zlib.crc32(txt.encode())).split("0x")[1].rjust(8, "0")
        cs = cs[0:2], cs[2:4]
        cs = [int(c, 16) for c in cs]
        cs = [(c*(cmax-cmin))//255+cmin for c in cs]

        rgb = [cs[0], int(cs[0]*0.95+0.05*cs[1]), cs[1]]

        rgb = [hex(c)[2:].rjust(2, "0") for c in rgb]
        rgb = "#" + "".join(rgb)
        return rgb

    def colorhash(self, txt, cmin:int=0, cmax:int=255):
        txt = txt + self.color_salt
        if self.color_mode == "full":
            return self.colorhash_full(txt, cmin=cmin, cmax=cmax)
        elif self.color_mode == "dalton":
            return self.colorhash_dalton(txt, cmin=cmin, cmax=cmax)
        else:
            raise ValueError(f"Unknown mode {self.color_mode}")

    def PascalCase_To_snake_case(self, txt):
        out = ""
        is_previous_upper = True
        for c in txt:
            is_current_upper = c.upper() == c
            if is_current_upper and not is_previous_upper:
                out += "_"
            out += c.lower()
            is_previous_upper = is_current_upper
        return out

    def format(self, txt):
        return txt.replace("\n", "\\n")

    def add_node(self, node, subgraph=None):
        node = self.format(node)

        if subgraph is not None:
            if subgraph not in self.subgraph_dict.keys():
                self.subgraph_dict[subgraph] = []
            self.subgraph_dict[subgraph].append(node)

        if node not in self.node_dict.keys():
            self.node_dict[node] = set()

    def add_start(self, target_node, caption="START"):
        # Add START node with custom attributes
        self.add_node(caption)
        fontcolor = "#999999"
        self.node_styles_dict[caption] = f'[label="{caption}" fontcolor="{fontcolor}" shape="none" style=""]'
        self.add_connection(caption, target_node)
        self.connection_styles_dict[(caption, target_node)] = f'[label="" color="{fontcolor}" style="dashed"]'
        

    def add_connection(self, node0, node1, label=None):
        label = "" if label is None else label
        node0 = self.format(node0)
        node1 = self.format(node1)
        label = self.format(label)
        self.node_dict[node0].add((node1, label))

    def generate_header(self):
        msg = ""
        msg += 'digraph "' + self.name + '"{\n'
        msg += f'\tnode [shape=rectangle style=filled];\n'
        msg += f'\n'
        return msg

    def generate_subgraphs(self):
        msg = ""
        for i, subgraph in enumerate(self.subgraph_dict):
            msg += f'\tsubgraph "cluster_{subgraph}" ' + "{\n"
            msg += '\t\tstyle=filled;\n'
            msg += '\t\tcolor=lightgrey;\n'
            msg += '\t\tnode [style=filled];\n'
            msg += '\t\t' + ' '.join([f'"{node}"' for node in self.subgraph_dict[subgraph]]) + ';\n'
            msg += f'\t\tlabel="{subgraph}";\n'
            msg += '\t}\n'
            msg += "\n"
        return msg

    def generate_nodes(self):
        msg = ""
        for i, node in enumerate(sorted(self.node_dict.keys())):
            col = self.colors[node]
            node_style = f'[label="{node}" fillcolor="{col}" fontcolor="#dddddd"]'
            node_style = self.node_styles_dict[node] if node in self.node_styles_dict else node_style
            msg += f'\t"{node}" {node_style}\n'
        msg += "\n"
        return msg

    def generate_connections(self):
        msg = ""
        for i, node0 in enumerate(sorted(self.node_dict.keys())):
            for connection in sorted(self.node_dict[node0]):
                node1, label = connection
                col = self.colors[node1] if self.color_matches_dst_node else self.colors[node0]

                connection_style:str
                if (node0, node1) in self.connection_styles_dict.keys():
                    connection_style = self.connection_styles_dict[(node0, node1)]
                else:
                    connection_style = f'[label="{label}" color="{col}" fontcolor="{col}"]'

                msg += f'\t"{node0}" -> "{node1}" {connection_style}\n'
        return msg


    def generate_footer(self):
        return "}\n"


    def generate(self) -> str:
        for node in self.node_dict.keys():
            if node not in self.colors.keys():
                self.colors[node] = self.colorhash(node.split("\\n")[0], cmin=64, cmax=180)

        msg = self.generate_header()
        msg += self.generate_subgraphs()
        msg += self.generate_nodes()
        msg += self.generate_connections()

        msg += self.generate_footer()
        return msg


def main():
    graph = Graphviz("test")
    graph.add_node("N1")
    graph.add_node("N2")
    graph.add_node("N3")
    graph.add_node("N4")

    graph.add_connection("N1", "N2")
    graph.add_connection("N2", "N3")
    graph.add_connection("N3", "N4")
    graph.add_connection("N1", "N3")

    res = graph.generate()
    print(res)


if __name__ == '__main__':
    main()


