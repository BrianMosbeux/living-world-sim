import unittest

from sim.world import Terrain, Tile


class TestTerrain(unittest.TestCase):
    def test_terrain_enum(self):
        expected = [
            "GRASS: grass",
            "STEPPE: steppe",
            "FOREST: forest",
            "DESERT: desert",
            "MONTAIN: montain",
            "WATER: water",
        ]
        output = []
        for i in Terrain:
            output.append(f"{i.name}: {i.value}")
        self.assertEqual(expected, output)


class TestTile(unittest.TestCase):
    def test_water_tile_walkable(self):
        tile = Tile(0, 0, Terrain.WATER, None)
        self.assertEqual(tile.is_walkable, False)

    def test_grass_tile_walkable(self):
        tile = Tile(0, 0, Terrain.GRASS, None)
        self.assertEqual(tile.is_walkable, True)
