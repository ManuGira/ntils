import matplotlib.pyplot as plt
import pandas as pd

class CombinedPlot:
    def __init__(self, data_frame: pd.DataFrame):
        # fig must display on top left of my screen
        fig, ax = plt.subplots(figsize=(14, 8))

        # Plot the first column on the first axis
        # axis_x.set_xlabel(x_header)

        fig.canvas.manager.window.wm_geometry("+50+50")
        data_frame_columns = set(data_frame.columns)

        absiss_name = {"Depth [um]", "Pd (nm)", "IndenterDz"}.intersection(data_frame_columns)
        absiss_name = list(absiss_name)[0]
        x_data = data_frame[absiss_name].values

        ordinate_name = {"IndenterLoad [N]", "Fn (mN)", "IndenterFn"}.intersection(data_frame_columns)
        ordinate_name = list(ordinate_name)[0]
        y_data = data_frame[ordinate_name].values

        line, = ax.plot(x_data, y_data, '-', linewidth=2)


        print("", flush=True)

        plt.tight_layout()
        #
        # fig.canvas.manager.window.wm_geometry("+10+10")

        # We'd normally specify a reasonable "interval" here...
        plt.grid()
        plt.show()


# enumerate SuperStyles:
import enum
class SuperStyle(enum.Enum):
    Curve = enum.auto()
    Dots = enum.auto()
    CurveAndDot = enum.auto()
    Stems = enum.auto()

class MySuperPlot:
    color_cycle = plt.cm.tab10.colors

    def __init__(self, N, title="My Super Plot"):
        # fig must display on top left of my screen
        # fig must contains N subplots in a column
        self.fig, self.axs = plt.subplots(N, figsize=(14, 8))
        if N == 1:
            self.axs = [self.axs]
            
        self.fig.suptitle(title)
        self.fig.canvas.manager.window.wm_geometry("+50+50")
        self.counts: list[int] = [0] * N  # number of plots in each subplot

        # add semi-transparent horizontal and vertical lines to each subplot to represent x and y axis
        for ax in self.axs:
            ax.axhline(0, color='k', linestyle='-', linewidth=1, alpha=0.75)
            ax.axvline(0, color='k', linestyle='-', linewidth=1, alpha=0.75)

    def add(self, i, xs, ys, label, super_style=SuperStyle.Curve, **kwargs):
        ax = self.axs[i]
        color = self.color_cycle[self.counts[i] % len(self.color_cycle)]

        if super_style == SuperStyle.CurveAndDot:
            (line,) = ax.plot(xs, ys, ".", color=color)
            (line,) = ax.plot(xs, ys, "-", label=label, color=color, linewidth=1)
        elif super_style == SuperStyle.Dots:
            (line,) = ax.plot(xs, ys, ".", label=label, color=color, linewidth=2)
        elif super_style == SuperStyle.Curve:
            (line,) = ax.plot(xs, ys, "-", label=label, color=color, linewidth=2)
        elif super_style == SuperStyle.Stems:
            markerline, stemlines, baseline = ax.stem(xs, ys, linefmt='-', markerfmt='o', basefmt=" ", label=label)
            plt.setp(stemlines, 'color', color)
            plt.setp(markerline, 'color', color)
        self.counts[i] += 1



    def get_ax(self, i):
        return self.axs[i]

    def __getitem__(self, i):
        return self.axs[i]

    def set_ax(self, i, **kwargs):
        ax = self.axs[i]
        ax.set(**kwargs)

    def render(self):
        for ax in self.axs:
            ax.grid(True)
            ax.legend(
                loc="upper right",
                bbox_to_anchor=(0.99, 0.9),
                bbox_transform=ax.transAxes,
                framealpha=0.9,

            )
        self.fig.tight_layout()
    
    def savefig(self, filename):
        self.render()
        self.fig.savefig(filename)

    def show(self):
        self.render()
        self.fig.show()
        plt.pause(0)

class TwinXPlot:
    color_cycle = plt.cm.tab10.colors
    def __init__(self, data_frame):

        columns: list[str] = list(data_frame.columns)
        x_header: str = columns[0]
        y_headers: list[str] = columns[1:]

        # fig must display on top left of my screen
        fig, axis_x = plt.subplots(figsize=(14, 8))

        # Plot the first column on the first axis
        #axis_x.set_xlabel(x_header)

        fig.canvas.manager.window.wm_geometry("+50+50")

        self.lines = []
        self.axes_y = []
        x_data = data_frame[x_header].values
        for i, column in enumerate(y_headers):
            color = TwinXPlot.color_cycle[i % len(TwinXPlot.color_cycle)]

            # 1d array of y values
            y_data = data_frame[column].values

            axis_y = axis_x.twinx()
            axis_y.spines["right"].set_position(("outward", 50 * (i+1)))

            axis_y.set_ylabel(column, color=color)
            axis_y.tick_params(axis='y', labelcolor=color)

            line, = axis_y.plot(x_data, y_data, '.', color=color)
            line, = axis_y.plot(x_data, y_data, '-', label=column, color=color, linewidth=1)


            self.lines.append(line)
            self.axes_y.append(axis_y)

        print("", flush=True)
        fig.legend(loc="upper left", bbox_to_anchor=(0.1, 0.9), bbox_transform=axis_x.transAxes)

        plt.tight_layout()
        #
        # fig.canvas.manager.window.wm_geometry("+10+10")

        # We'd normally specify a reasonable "interval" here...
        plt.grid()
        plt.show()
