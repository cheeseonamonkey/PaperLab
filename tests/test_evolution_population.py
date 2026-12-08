"""Tests for review-only evolutionary search scaffolding."""
import unittest

import families

from evolution_lab.population import (
    ASSET_CONDITIONING, Fitness, Genome, Scored, _additive_jitter, mate,
    next_generation, primary_assets, quality, rank, seed_population,
)


def genome(name: str, width: int = 64, depth: int = 2,
           source: str = "none", arbitrage: str = "none") -> Genome:
    return Genome(
        id=name,
        kind="gru",
        width=width,
        depth=depth,
        nonlinearity="GELU",
        extra_source=source,
        arbitrage_family=arbitrage,
        generation=0,
    )


def fitness(delta: float) -> Fitness:
    return Fitness(
        brier_delta=delta,
        log_loss_delta=delta,
        calibration_error=0.0,
        validation_markets=300,
        fold_wins=2 if delta < 0 else 0,
        fold_count=2,
        worst_asset_brier_delta=delta,
        worst_horizon_brier_delta=delta,
        stability=0.5,
    )


class TestEvolutionPopulation(unittest.TestCase):
    def test_every_genome_covers_every_primary_asset(self):
        assets = primary_assets()
        self.assertEqual(assets, tuple(sorted(families.SERIES)))
        self.assertEqual(genome("g").asset_scope, assets)
        with self.assertRaises(ValueError):
            Genome("bad", "gru", 64, 2, "GELU", asset_scope=assets[:-1])

    def test_additive_mutation_is_probabilistically_biased(self):
        import random
        rng = random.Random(7)
        values = [_additive_jitter(rng, 1.0) for _ in range(1000)]
        self.assertGreater(sum(value > 0 for value in values), 800)

    def test_mating_grows_offspring_and_keeps_asset_scope(self):
        strong = Scored(genome("a", 64, 2, "coinbase_order_flow"), fitness(-0.001))
        weak = Scored(genome("b", 64, 2, "none", "cross_horizon_carry_check"), fitness(-0.0001))
        child = mate(strong, weak, "child", seed=42)
        self.assertGreater(child.width, 64)
        self.assertGreaterEqual(child.depth, 2)
        self.assertEqual(child.parents, ("a", "b"))
        self.assertEqual(child.asset_scope, primary_assets())
        self.assertIn(child.extra_source, ("coinbase_order_flow", "none"))
        self.assertIn(child.arbitrage_family,
                      ("none", "cross_horizon_carry_check", "cross_market_basis_check",
                       "calibration_reversion_check"))
        self.assertIn(child.asset_conditioning, ASSET_CONDITIONING)

    def test_rank_and_next_generation_cut_the_rest(self):
        scored = tuple(
            Scored(genome("g%03d" % i, 32 + (i % 3) * 8), fitness(-0.001 + i * 0.00001))
            for i in range(60)
        )
        ordered = rank(scored)
        self.assertEqual(ordered[0].genome.id, "g000")
        generation = next_generation(scored, target_size=100, seed=11)
        self.assertEqual(len(generation.survivors), 33)
        self.assertEqual(len(generation.offspring), 67)
        self.assertEqual(len(generation.retired), 20)
        self.assertEqual(len(generation.population), 100)
        self.assertEqual(generation.survivors[0].id, "g000")
        self.assertEqual([g.id for g in generation.retired],
                         ["g%03d" % i for i in range(40, 60)])
        self.assertTrue(all(child.asset_scope == primary_assets()
                            for child in generation.offspring))
        self.assertEqual(len({child.id for child in generation.offspring}), 67)

    def test_seed_population_is_asset_agnostic(self):
        population = seed_population(("gru", "lstm", "tsmixer"), target_size=40)
        self.assertEqual(len(population), 40)
        self.assertTrue(all(g.asset_scope == primary_assets() for g in population))
        self.assertEqual(len({g.id for g in population}), 40)

    def test_quality_rewards_lower_deltas(self):
        better = fitness(-0.002)
        worse = fitness(-0.0001)
        self.assertGreater(quality(better), quality(worse))

    def test_sample_count_does_not_dominate_brier(self):
        better = Fitness(
            brier_delta=-0.001, log_loss_delta=-0.001, calibration_error=0.0,
            validation_markets=20, fold_wins=0, fold_count=2,
            worst_asset_brier_delta=-0.001, worst_horizon_brier_delta=-0.001,
            stability=0.0,
        )
        worse = Fitness(
            brier_delta=-0.0001, log_loss_delta=-0.0001, calibration_error=0.0,
            validation_markets=2000, fold_wins=0, fold_count=2,
            worst_asset_brier_delta=-0.0001, worst_horizon_brier_delta=-0.0001,
            stability=0.0,
        )
        self.assertGreater(quality(better), quality(worse))


if __name__ == "__main__":
    unittest.main()
