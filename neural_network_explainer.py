"""
How Neural Networks Learn - 60 Second Explainer Animation
Based on scenes.md plan for general audience (no technical background)
"""

from manim import *
import numpy as np

COLORS = {
    "primary": "#58C4DD",
    "secondary": "#F5D76E",
    "accent": "#5CD85C",
    "error": "#FF6B6B",
    "background": "#1A1A2E",
}

PRIMARY = "#58C4DD"
SECONDARY = "#F5D76E"
ACCENT = "#5CD85C"
ERROR = "#FF6B6B"
BG = "#1A1A2E"


class NeuralNetworkExplainer(Scene):
    def construct(self):
        self.camera.background_color = BG

        self.scene1_guessing_machine()
        self.scene2_how_wrong()
        self.scene3_rolling_downhill()
        self.scene4_working_backwards()
        self.scene5_repeat_until_great()

    def create_network_layer(self, n_nodes, color=PRIMARY):
        nodes = VGroup(*[
            Circle(radius=0.3, fill_opacity=0.8, stroke_color=WHITE, stroke_width=2)
            for _ in range(n_nodes)
        ])
        for node in nodes:
            node.set_fill(color)
        nodes.arrange(DOWN, buff=0.5)
        return nodes

    def create_connections(self, layer1, layer2, color=PRIMARY, opacity=0.3):
        connections = VGroup()
        for n1 in layer1:
            for n2 in layer2:
                line = Line(n1.get_right(), n2.get_left(), buff=0.2)
                line.set_stroke(color, width=1, opacity=opacity)
                connections.add(line)
        return connections

    def scene1_guessing_machine(self):
        input_layer = self.create_network_layer(4, SECONDARY)
        input_layer.shift(LEFT * 4)

        hidden_layer = self.create_network_layer(5, PRIMARY)
        hidden_layer.shift(ORIGIN)

        output_layer = self.create_network_layer(3, ACCENT)
        output_layer.shift(RIGHT * 4)

        conn1 = self.create_connections(input_layer, hidden_layer)
        conn2 = self.create_connections(hidden_layer, output_layer)

        network = VGroup(conn1, conn2, input_layer, hidden_layer, output_layer)

        self.play(FadeIn(network, run_time=1.5))

        data_dots = VGroup(*[Dot(color=SECONDARY, radius=0.15) for _ in range(4)])
        data_dots.arrange(DOWN, buff=0.5)
        data_dots.move_to(input_layer)

        self.play(LaggedStart(*[FadeIn(dot) for dot in data_dots], lag_ratio=0.15))

        for i, dot in enumerate(data_dots):
            target_node = hidden_layer[i] if i < len(hidden_layer) else hidden_layer[-1]
            self.play(dot.animate.move_to(target_node), run_time=0.5)
            self.remove(dot)
            pulse = Circle(radius=0.15, color=SECONDARY, fill_opacity=0.5)
            pulse.move_to(target_node)
            self.add(pulse)
            self.play(FadeOut(pulse), run_time=0.3)

        self.wait(1)

        self.input_layer = input_layer
        self.hidden_layer = hidden_layer
        self.output_layer = output_layer
        self.conn1 = conn1
        self.conn2 = conn2

    def scene2_how_wrong(self):
        guess_label = Text("Guess:", font_size=36, color=WHITE).to_edge(UP, buff=1.5)
        guess_value = Text("0.73", font_size=48, color=ERROR).next_to(guess_label, RIGHT)

        self.play(Write(guess_label))
        self.play(Write(guess_value))

        target_label = Text("Target:", font_size=36, color=WHITE).next_to(guess_label, DOWN, buff=0.8)
        target_value = Text("0.95", font_size=48, color=ACCENT).next_to(target_label, RIGHT)

        self.play(Write(target_label))
        self.play(Write(target_value))

        arrow = Arrow(
            guess_value.get_right() + RIGHT * 0.3,
            target_value.get_left() + LEFT * 0.3,
            buff=0.1,
            color=ERROR,
            stroke_width=3
        )

        error_label = Text("Error", font_size=36, color=ERROR).next_to(arrow, UP, buff=0.3)
        error_value = Text("0.22", font_size=48, color=ERROR).move_to(arrow.get_center())

        self.play(Create(arrow))
        self.play(Write(error_label))
        self.wait(2)

        self.error_group = VGroup(arrow, error_label, error_value, guess_label, guess_value, target_label, target_value)

    def scene3_rolling_downhill(self):
        self.clear()
        self.camera.background_color = BG

        axes = ThreeDAxes(
            x_range=[-3, 3, 1],
            y_range=[-3, 3, 1],
            z_range=[0, 3, 1],
            x_length=6,
            y_length=6,
            z_length=3,
        )

        def loss_surface(u, v):
            x = 2 * u - 1
            y = 2 * v - 1
            z = 0.3 * (x**2 + y**2) + 0.1
            return np.array([x, y, z])

        surface = Surface(
            loss_surface,
            u_range=[0, 1],
            v_range=[0, 1],
            fill_opacity=0.7,
            resolution=(30, 30),
        )
        surface.set_fill_by_checkerboard(PRIMARY, "#4488AA")

        ball = Sphere(radius=0.15, resolution=(20, 20))
        ball.set_color(ERROR)
        ball.move_to(np.array([1.5, 1.5, 2]))

        self.set_camera_orientation(phi=75 * DEGREES, theta=-45 * DEGREES)

        self.play(Create(axes), run_time=2)
        self.play(Create(surface), run_time=2)
        self.play(GrowFromCenter(ball), run_time=1)

        descent_points = [
            np.array([1.5, 1.5, 2]),
            np.array([1.0, 1.0, 0.8]),
            np.array([0.5, 0.5, 0.5]),
            np.array([0.0, 0.0, 0.2]),
            np.array([-0.3, -0.3, 0.15]),
        ]

        for point in descent_points[1:]:
            self.play(
                ball.animate.move_to(point),
                run_time=1.5,
                rate_func=smooth
            )

        self.wait(1)

        self.ball = ball
        self.surface = surface
        self.axes = axes

    def scene4_working_backwards(self):
        self.clear()
        self.camera.background_color = BG

        input_layer = self.create_network_layer(4, SECONDARY)
        input_layer.shift(LEFT * 4)

        hidden_layer = self.create_network_layer(5, PRIMARY)
        hidden_layer.shift(ORIGIN)

        output_layer = self.create_network_layer(3, ACCENT)
        output_layer.shift(RIGHT * 4)

        conn1 = self.create_connections(input_layer, hidden_layer)
        conn2 = self.create_connections(hidden_layer, output_layer)

        network = VGroup(input_layer, hidden_layer, output_layer, conn1, conn2)

        self.add(network)

        output_error = Circle(radius=0.4, color=ERROR, fill_opacity=0.5)
        output_error.move_to(output_layer[1])
        error_text = Text("-0.22", font_size=20, color=WHITE).move_to(output_error)

        self.play(GrowFromCenter(output_error), run_time=0.5)
        self.play(Write(error_text), run_time=0.5)

        backward_arrow1 = Arrow(
            output_layer[1].get_left(),
            hidden_layer[2].get_right(),
            buff=0.1,
            color=ERROR,
            stroke_width=3
        )

        self.play(Create(backward_arrow1), run_time=0.8)

        hidden_error = Circle(radius=0.3, color=ERROR, fill_opacity=0.5)
        hidden_error.move_to(hidden_layer[2])
        hidden_error_text = Text("-0.15", font_size=16, color=WHITE).move_to(hidden_error)

        self.play(GrowFromCenter(hidden_error), run_time=0.5)
        self.play(Write(hidden_error_text), run_time=0.5)

        backward_arrow2 = Arrow(
            hidden_layer[2].get_left(),
            input_layer[1].get_right(),
            buff=0.1,
            color=ERROR,
            stroke_width=2
        )

        self.play(Create(backward_arrow2), run_time=0.8)

        weight_label = Text("Adjust weights", font_size=24, color=SECONDARY).to_edge(DOWN, buff=0.5)
        self.play(Write(weight_label))

        self.wait(2)

    def scene5_repeat_until_great(self):
        self.clear()
        self.camera.background_color = BG

        network = VGroup()

        input_layer = self.create_network_layer(4, SECONDARY)
        input_layer.shift(LEFT * 3)

        hidden_layer = self.create_network_layer(5, PRIMARY)
        hidden_layer.shift(ORIGIN)

        output_layer = self.create_network_layer(3, ACCENT)
        output_layer.shift(RIGHT * 3)

        conn1 = self.create_connections(input_layer, hidden_layer)
        conn2 = self.create_connections(hidden_layer, output_layer)

        network.add(input_layer, hidden_layer, output_layer, conn1, conn2)
        self.add(network)

        error_values = ["0.80", "0.45", "0.18", "0.05"]
        error_colors = [ERROR, "#FFAA00", "#AAFF00", ACCENT]

        for i, (err, col) in enumerate(zip(error_values, error_colors)):
            if i == 0:
                error_text = Text(f"Error: {err}", font_size=36, color=col)
            else:
                error_text = Text(f"Error: {err}", font_size=36, color=col)
                error_text.move_to(network)

            if i > 0:
                self.play(Transform(error_text, error_text), run_time=0.5)
            else:
                error_text.next_to(network, DOWN, buff=1)
                self.play(Write(error_text), run_time=0.5)

            self.wait(1.5)

        final_check = Text("✓", font_size=72, color=ACCENT)
        final_check.next_to(output_layer, RIGHT, buff=1)
        self.play(GrowFromCenter(final_check), run_time=1)

        learn_text = Text("Learned!", font_size=48, color=ACCENT)
        learn_text.next_to(final_check, RIGHT, buff=0.3)
        self.play(Write(learn_text), run_time=0.8)

        self.wait(2)


if __name__ == "__main__":
    import manim
    manim.scene.scene.Scene
