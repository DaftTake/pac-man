from src.entities.player import Player


def test_initial_state():
    p = Player((10, 8), 3)
    assert p.position == (10, 8)
    assert p.spawn == (10, 8)
    assert p.direction is None
    assert p.next_direction is None
    assert p.lives == 3