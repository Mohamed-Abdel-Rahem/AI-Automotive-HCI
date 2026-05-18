import math

import time

from collections import deque





class OneDollarRecognizer:





    def __init__(self):

        self.templates = {

            "Circle": self._circle_template(),

            "Square": [(0, 0), (1, 0), (1, 1), (0, 1), (0, 0)],

            "Triangle": [(0.5, 0), (1, 1), (0, 1), (0.5, 0)],

            "Zigzag": [(0, 0.2), (0.25, 0.8), (0.5, 0.2), (0.75, 0.8), (1, 0.2)],

        }

        self.templates = {k: self._normalize(v) for k, v in self.templates.items()}



    def recognize(self, points: list[tuple[float, float]]) -> tuple[str, float]:

        if len(points) < 12:

            return "None", 0.0

        heuristic = self._recognize_by_shape_rules(points)

        if heuristic[0] != "Unknown":

            return heuristic

        candidate = self._normalize(points)

        best_name, best_dist = "None", float("inf")

        for name, template in self.templates.items():

            dist = self._path_distance(candidate, template)

            if dist < best_dist:

                best_name, best_dist = name, dist

        score = max(0.0, 1.0 - best_dist / 0.75)

        return (best_name, score) if score >= 0.45 else ("Unknown", score)


    def _recognize_by_shape_rules(self, points):

        points = self._resample(points, 80)

        xs = [p[0] for p in points]

        ys = [p[1] for p in points]

        width = max(xs) - min(xs)

        height = max(ys) - min(ys)

        diag = math.hypot(width, height) or 1.0

        path_len = self._path_length(points)

        closure = math.dist(points[0], points[-1]) / diag

        closed = closure < 0.35

        corners = self._corner_count(points)

        zigzag_turns = self._zigzag_turn_count(points)

        if not closed and zigzag_turns >= 3:

            return "Zigzag", min(0.95, 0.60 + zigzag_turns * 0.08)

        if closed:

            if 2 <= corners <= 3:

                return "Triangle", 0.86

            if 4 <= corners <= 6:

                ratio = width / (height or 1.0)

                if 0.35 <= ratio <= 2.8:

                    return "Square", 0.86

            circularity = path_len / (2 * math.pi * (diag / 2))

            if 0.72 <= circularity <= 1.55 and corners <= 3:

                return "Circle", 0.84

        return "Unknown", 0.0


    def _corner_count(self, points):

        simplified = self._simplify_points(points, 0.10)

        if len(simplified) >= 2 and math.dist(simplified[0], simplified[-1]) < 0.18:

            simplified = simplified[:-1]

        if len(simplified) < 3:

            return 0

        count = 0

        for i in range(len(simplified)):

            a = simplified[i - 1]

            b = simplified[i]

            c = simplified[(i + 1) % len(simplified)]

            v1 = (b[0] - a[0], b[1] - a[1])

            v2 = (c[0] - b[0], c[1] - b[1])

            if self._angle_between(v1, v2) > 45:

                count += 1

        return count


    def _zigzag_turn_count(self, points):

        simplified = self._simplify_points(points, 0.08)

        if len(simplified) < 4:

            return 0

        turns = 0

        last_sign = 0

        for a, b, c in zip(simplified[:-2], simplified[1:-1], simplified[2:]):

            v1 = (b[0] - a[0], b[1] - a[1])

            v2 = (c[0] - b[0], c[1] - b[1])

            cross = v1[0] * v2[1] - v1[1] * v2[0]

            sign = 1 if cross > 0.01 else -1 if cross < -0.01 else 0

            if sign and last_sign and sign != last_sign:

                turns += 1

            if sign:

                last_sign = sign

        return turns


    @staticmethod

    def _angle_between(v1, v2):

        n1 = math.hypot(v1[0], v1[1])

        n2 = math.hypot(v2[0], v2[1])

        if not n1 or not n2:

            return 0.0

        dot = max(-1.0, min(1.0, (v1[0] * v2[0] + v1[1] * v2[1]) / (n1 * n2)))

        return math.degrees(math.acos(dot))


    @staticmethod

    def _simplify_points(points, tolerance):

        if not points:

            return []

        simplified = [points[0]]

        for point in points[1:]:

            if math.dist(point, simplified[-1]) >= tolerance:

                simplified.append(point)

        if simplified[-1] != points[-1]:

            simplified.append(points[-1])

        return simplified



    def _normalize(self, points):

        points = self._resample(points, 64)

        points = self._rotate_to_zero(points)

        points = self._scale_to_square(points)

        return self._translate_to_origin(points)



    @staticmethod

    def _circle_template():

        return [

            (math.cos(2 * math.pi * i / 64), math.sin(2 * math.pi * i / 64))

            for i in range(65)

        ]



    @staticmethod

    def _path_length(points):

        return sum(

            math.dist(points[i - 1], points[i])

            for i in range(1, len(points))

        )



    def _resample(self, points, n):

        points = list(points)

        total = self._path_length(points)

        if total <= 0:

            return points[:1] * n

        targets = [i * total / (n - 1) for i in range(n)]

        sampled = [points[0]]

        target_i = 1

        walked = 0.0

        for a, b in zip(points[:-1], points[1:]):

            segment = math.dist(a, b)

            if segment <= 0:

                continue

            while target_i < len(targets) and walked + segment >= targets[target_i]:

                t = (targets[target_i] - walked) / segment

                sampled.append((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))

                target_i += 1

            walked += segment

        while len(sampled) < n:

            sampled.append(points[-1])

        return sampled[:n]



    @staticmethod

    def _centroid(points):

        return (

            sum(p[0] for p in points) / len(points),

            sum(p[1] for p in points) / len(points),

        )



    def _rotate_to_zero(self, points):

        c = self._centroid(points)

        angle = math.atan2(c[1] - points[0][1], c[0] - points[0][0])

        cos_a, sin_a = math.cos(-angle), math.sin(-angle)

        return [

            (

                (p[0] - c[0]) * cos_a - (p[1] - c[1]) * sin_a + c[0],

                (p[0] - c[0]) * sin_a + (p[1] - c[1]) * cos_a + c[1],

            )

            for p in points

        ]



    @staticmethod

    def _scale_to_square(points):

        xs = [p[0] for p in points]

        ys = [p[1] for p in points]

        width = max(xs) - min(xs) or 1.0

        height = max(ys) - min(ys) or 1.0

        size = max(width, height)

        return [((p[0] - min(xs)) / size, (p[1] - min(ys)) / size) for p in points]



    def _translate_to_origin(self, points):

        c = self._centroid(points)

        return [(p[0] - c[0], p[1] - c[1]) for p in points]



    @staticmethod

    def _path_distance(a, b):

        return sum(math.dist(pa, pb) for pa, pb in zip(a, b)) / len(a)





class TrajectoryBuffer:

    def __init__(self, max_points=96, idle_timeout=0.65, min_path=0.18, live_interval=1.0, min_move=0.008):

        self.points = deque(maxlen=max_points)

        self.last_update = 0.0
        self.last_emit = 0.0

        self.idle_timeout = idle_timeout

        self.min_path = min_path
        self.live_interval = live_interval
        self.min_move = min_move

        self.recognizer = OneDollarRecognizer()



    def add(self, point: tuple[float, float] | None):

        now = time.time()

        if point is None:

            return self.flush_if_idle(now)

        if self.points and math.dist(self.points[-1], point) < self.min_move:

            return self.flush_if_idle(now)

        self.points.append(point)

        self.last_update = now
        if now - self.last_emit >= self.live_interval and len(self.points) >= 24:
            result = self.recognize_current()
            if result and result[0] not in ("None", "Unknown"):
                self.last_emit = now
                return result

        return None



    def flush_if_idle(self, now=None):

        now = now or time.time()

        if self.points and now - self.last_update >= self.idle_timeout:

            return self.flush()

        return None



    def flush(self):

        points = list(self.points)

        self.points.clear()

        if self._path_length(points) < self.min_path:

            return "None", 0.0, points

        name, score = self.recognizer.recognize(points)

        return name, score, points

    def recognize_current(self):
        points = list(self.points)
        if self._path_length(points) < self.min_path:
            return "None", 0.0, points
        name, score = self.recognizer.recognize(points)
        return name, score, points



    @staticmethod

    def _path_length(points):

        if len(points) < 2:

            return 0.0

        return sum(math.dist(points[i - 1], points[i]) for i in range(1, len(points)))

