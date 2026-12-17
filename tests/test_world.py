import unittest

from sim.world import Resource, ResourceKind, Terrain, Tile, World


class TestTerrain(unittest.TestCase):
    def test_terrain_enum(self):
        expected = [
            "GRASS: grass",
            "STEPPE: steppe",
            "FOREST: forest",
            "DESERT: desert",
            "MOUNTAIN: mountain",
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


class TestResource(unittest.TestCase):
    def test_resource_creation(self):
        resource = Resource(
            kind=ResourceKind.BERRY, x=5, y=5, amount=5, max_amount=10, regen_interval=3
        )
        self.assertEqual(f"{resource}", "Resource(berry, 5, 0)")

    def test_resource_harvesting(self):
        resource = Resource(
            kind=ResourceKind.BERRY, x=5, y=5, amount=5, max_amount=10, regen_interval=3
        )
        resource.harvest(3)
        self.assertEqual(resource.amount, 2)
        self.assertEqual(resource.is_depleted, False)
        resource.harvest(3)
        self.assertEqual(resource.is_depleted, True)

    def test_resource_tick(self):
        resource = Resource(
            kind=ResourceKind.BERRY, x=5, y=5, amount=5, max_amount=10, regen_interval=3
        )
        for i in range(3):
            resource.tick()
            if i < 2:
                self.assertEqual(resource.ticks_since_regen, i + 1)
        self.assertEqual(resource.ticks_since_regen, 0)
        self.assertEqual(resource.amount, 6)

    def test_resource_tick_above_max(self):
        resource = Resource(
            kind=ResourceKind.BERRY, x=5, y=5, amount=5, max_amount=10, regen_interval=3
        )
        for _ in range(15):
            resource.tick()
        self.assertEqual(resource.amount, 10)
        for _ in range(3):
            resource.tick()
        self.assertEqual(resource.amount, 10)


class TestWorld(unittest.TestCase):
    def test_get_tile(self):
        world = World(20, 20)
        expected = Tile(5, 5, Terrain.GRASS, None)
        result = world.get_tile(5, 5)
        self.assertEqual(expected, result)

    def test_tile_out_of_range(self):
        with self.assertRaises(IndexError):
            world = World(20, 20)
            result = world.get_tile(-1, -1)
            expected = "Tile(-1, -1) is not within the world borders"

    def test_resource_depletion_and_regeneration_in_world(self):
        world = World(width=10, height=10, seed=42)
        bush = Resource(
            kind=ResourceKind.BERRY,
            x=3,
            y=4,
            amount=2,
            max_amount=3,
            regen_interval=5,
        )
        world.add_resource(bush)
        # Harvest all berries
        self.assertEqual(bush.harvest(2), 2)
        self.assertTrue(bush.is_depleted)
        # Advance 4 ticks -> still 0
        for _ in range(4):
            world.tick()
        self.assertEqual(bush.amount, 0)
        # 5th tick -> regenerates 1 berry
        world.tick()
        self.assertEqual(bush.amount, 1)
        self.assertFalse(bush.is_depleted)
