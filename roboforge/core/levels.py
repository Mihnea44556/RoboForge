DEFAULT_LEVEL = {
    "size": (900.0, 540.0),
    "robot_start": (140.0, 270.0),
    "robot_angle": 0.0,
    "obstacles": (
        ((380.0, 200.0), (80.0, 60.0)),
        ((600.0, 270.0), (20.0, 240.0)),
    ),
    "crates": (
        {
            "id": "crate-1",
            "position": (460.0, 340.0),
            "size": (40.0, 40.0),
            "mass": 3.0,
            "angle": 0.0,
        },
    ),
    "goal": ((800.0, 440.0), (100.0, 100.0)),
}

# Convert original image pixels to world units without changing proportions
TECH_LAB_SCALE = 900.0 / 1956.0


def _lab_point(x, y):
    return (x * TECH_LAB_SCALE, y * TECH_LAB_SCALE)


def _lab_rectangle(left, top, right, bottom):
    center = _lab_point((left + right) / 2, (top + bottom) / 2)
    size = _lab_point(right - left, bottom - top)
    return (center, size)


TECH_LAB_LEVEL = {
    "size": _lab_point(1956, 1244),
    "robot_start": _lab_point(138, 628),
    "robot_angle": 0.0,
    "background": "tech_lab_map.png",
    "walls": (
        (_lab_point(70, 85), _lab_point(1885, 85)),
        (_lab_point(70, 1170), _lab_point(1885, 1170)),
        (_lab_point(70, 85), _lab_point(70, 1170)),
        (_lab_point(1885, 85), _lab_point(1885, 1170)),
    ),
    "obstacles": (
        # Equipment along the top edge
        _lab_rectangle(80, 95, 440, 210),
        _lab_rectangle(675, 95, 1160, 210),
        _lab_rectangle(1270, 95, 1640, 210),

        # Upper L-shaped equipment
        _lab_rectangle(1155, 330, 1275, 565),
        _lab_rectangle(1275, 450, 1395, 565),

        # Monitor station on the right
        _lab_rectangle(1515, 330, 1755, 570),

        # Lower-left L-shaped equipment
        _lab_rectangle(195, 690, 315, 930),
        _lab_rectangle(315, 805, 435, 930),

        # Lower equipment groups
        _lab_rectangle(690, 700, 1020, 930),
        _lab_rectangle(555, 935, 915, 1045),
        _lab_rectangle(1275, 690, 1635, 930),
        _lab_rectangle(1395, 940, 1755, 1045),
    ),
    "crates": (
        {
            "id": "crate-1",
            "position": _lab_point(850, 620),
            "size": (40.0, 40.0),
            "mass": 3.0,
            "angle": 0.0,
        },
    ),
    "goal": _lab_rectangle(1755, 567, 1875, 687),
}

def _art_level(image, image_size, start, goal, bounds, obstacles, crate_position):
    """Build level data from original artwork pixel coordinates"""
    scale = 900.0 / image_size[0]

    def point(x, y):
        return (x * scale, y * scale)

    def rectangle(left, top, right, bottom):
        center = point((left + right) / 2, (top + bottom) / 2)
        size = point(right - left, bottom - top)
        return (center, size)

    left, top, right, bottom = bounds

    return {
        "size": point(*image_size),
        "robot_start": point(*start),
        "robot_angle": 0.0,
        "background": image,
        "walls": (
            (point(left, top), point(right, top)),
            (point(left, bottom), point(right, bottom)),
            (point(left, top), point(left, bottom)),
            (point(right, top), point(right, bottom)),
        ),
        "obstacles": tuple(
            rectangle(*coordinates)
            for coordinates in obstacles
        ),
        "crates": (
            {
                "id": "crate-1",
                "position": point(*crate_position),
                "size": (40.0, 40.0),
                "mass": 3.0,
                "angle": 0.0,
            },
        ),
        "goal": rectangle(*goal),
    }


CITY_LEVEL = _art_level(
    image="city_map.png",
    image_size=(1956, 1235),
    start=(147, 613),
    goal=(1763, 555, 1877, 674),
    bounds=(75, 75, 1885, 1160),
    obstacles=(
        # Structures along the top edge
        (205, 80, 565, 195),
        (805, 80, 1165, 195),
        (1520, 80, 1878, 200),

        # Central parking area and shop
        (680, 320, 1045, 555),
        (1280, 315, 1645, 555),

        # Raised planting beds
        (445, 560, 805, 675),
        (1165, 560, 1520, 675),

        # Structures along the bottom edge
        (85, 920, 205, 1035),
        (85, 1040, 445, 1150),
        (685, 1035, 1040, 1150),
        (1285, 1035, 1640, 1150),
        (1765, 920, 1878, 1150),
    ),
    crate_position=(950, 800),
)


GARDEN_LEVEL = _art_level(
    image="garden_map.png",
    image_size=(1984, 1276),
    start=(148, 633),
    goal=(1765, 567, 1888, 694),
    bounds=(75, 90, 1900, 1185),
    obstacles=(
        # Upper-left L-shaped flower bed
        (210, 100, 680, 210),
        (210, 210, 325, 455),

        # Greenhouse footprint approximated with two rectangles
        (810, 215, 1290, 450),
        (920, 100, 1170, 215),

        # Trellis
        (1425, 100, 1755, 455),

        # Pond is treated as an impassable obstacle
        (805, 570, 1165, 820),

        # Lower-left flower beds
        (200, 935, 570, 1170),

        # Lower-right L-shaped flower bed
        (1650, 820, 1765, 1175),
        (1290, 1065, 1650, 1175),
    ),
    crate_position=(650, 650),
)

for level, image, image_width, positions in (
    (
        TECH_LAB_LEVEL,
        "tech_lab_obstacle.png",
        1956,
        ((480, 380), (1000, 580), (1100, 1030))
    ),
    (
        CITY_LEVEL,
        "city_obstacle.png",
        1956,
        ((350, 300), (1100, 820), (1650, 750))
    ),
    (
        GARDEN_LEVEL,
        "garden_obstacle.png",
        1984,
        ((500, 450), (1300, 650), (1000, 950))
    )
):
    scale = 900.0 / image_width

    for crate in level["crates"]:
        crate["image"] = image

    for index, (x, y) in enumerate(positions, start=2):
        level["crates"] += (
            {
                "id": f"crate-{index}",
                "position": (x * scale, y * scale),
                "size": (40.0, 40.0),
                "mass": 3.0,
                "angle": 0.0,
                "image": image
            },
        )

LEVELS = {
    "default": DEFAULT_LEVEL,
    "garden": GARDEN_LEVEL,
    "city": CITY_LEVEL,
    "tech_lab": TECH_LAB_LEVEL,
}
