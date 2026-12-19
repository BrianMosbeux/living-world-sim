import unittest

from sim.agent import Agent, State


class TestAgent(unittest.TestCase):
    def test_position(self):
        agent = Agent(13, 15)
        self.assertEqual(agent.pos, (13, 15))

    def test_hungry(self):
        agent = Agent(x=13, y=15, hunger=6)
        agent.update_state()
        self.assertEqual(agent.state, State.SEEK_FOOD)
