"""Review-only evolutionary search scaffolding for the next model generation.

This module does not train, trade, promote checkpoints, or mutate paper state.
Every genome is valid for every registered primary asset; a caller supplies an
evaluator that returns out-of-sample metrics, and this module only performs
selection, crossover, additive-biased mutation, and retirement bookkeeping.
"""
from __future__ import annotations

import random
from collections.abc import Callable, Sequence
from dataclasses import dataclass, field

import families

PRIMARY_ASSETS = tuple(sorted(families.SERIES))
NONLINEARITIES = ("GELU", "SiLU", "Mish", "ReLU", "LeakyReLU", "Snake",
                  "Fourier", "RBF", "Spline", "Tanh")
ASSET_CONDITIONING = ("none", "asset_embedding", "per_asset_head")
ARBITRAGE_FAMILIES = ("none", "cross_horizon_carry_check", "cross_market_basis_check",
                      "calibration_reversion_check")
EXTRA_SOURCES = ("none", "coinbase_order_flow", "coinbase_trade_flow", "deribit_iv_skew")


def primary_assets() -> tuple[str, ...]:
    """All registered Polymarket US primary assets, in stable order."""
    return tuple(sorted(families.SERIES))


@dataclass(frozen=True)
class Genome:
    """A model recipe; a single recipe is intended for all registered assets."""
    id: str
    kind: str
    width: int
    depth: int
    nonlinearity: str
    hidden_multiplier: float = 2.0
    dropout: float = 0.10
    learning_rate: float = 0.00025
    regularization: float = 0.02
    asset_conditioning: str = "asset_embedding"
    extra_source: str = "none"
    arbitrage_family: str = "none"
    generation: int = 0
    parents: tuple[str, ...] = ()
    asset_scope: tuple[str, ...] = field(default_factory=primary_assets)

    def __post_init__(self) -> None:
        if not self.id or not self.kind:
            raise ValueError("genome id and kind are required")
        if self.width < 8 or self.depth < 1:
            raise ValueError("width must be >= 8 and depth >= 1")
        if self.nonlinearity not in NONLINEARITIES:
            raise ValueError("unsupported nonlinearity: " + str(self.nonlinearity))
        if self.asset_conditioning not in ASSET_CONDITIONING:
            raise ValueError("unsupported asset conditioning: " + str(self.asset_conditioning))
        if self.extra_source not in EXTRA_SOURCES:
            raise ValueError("unsupported extra source: " + str(self.extra_source))
        if self.arbitrage_family not in ARBITRAGE_FAMILIES:
            raise ValueError("unsupported arbitrage family: " + str(self.arbitrage_family))
        scope = tuple(self.asset_scope)
        if len(scope) != len(set(scope)) or set(scope) != set(primary_assets()):
            raise ValueError("asset_scope must cover every primary asset exactly once")
        object.__setattr__(self, "asset_scope", scope)


@dataclass(frozen=True)
class Fitness:
    """Out-of-sample metrics; deltas are model minus market, so lower is better."""
    brier_delta: float
    log_loss_delta: float
    calibration_error: float
    validation_markets: int
    fold_wins: int
    fold_count: int
    worst_asset_brier_delta: float
    worst_horizon_brier_delta: float
    stability: float
    asset_brier_deltas: dict[str, float] = field(default_factory=dict)
    complexity_penalty: float = 0.0
    source_cost_penalty: float = 0.0
    diversity_bonus: float = 0.0

    def __post_init__(self) -> None:
        if self.validation_markets < 0 or self.fold_count < 1:
            raise ValueError("invalid validation coverage")
        if not 0 <= self.fold_wins <= self.fold_count:
            raise ValueError("fold_wins must be within fold_count")
        if set(self.asset_brier_deltas) - set(primary_assets()):
            raise ValueError("asset_brier_deltas contains an unregistered asset")


@dataclass(frozen=True)
class Scored:
    genome: Genome
    fitness: Fitness


@dataclass(frozen=True)
class Generation:
    number: int
    survivors: tuple[Genome, ...]
    offspring: tuple[Genome, ...]
    retired: tuple[Genome, ...]

    @property
    def population(self) -> tuple[Genome, ...]:
        return self.survivors + self.offspring


def quality(fitness: Fitness) -> float:
    """Predeclared review score. Positive is better; no promotion is implied."""
    return (
        -1.00 * fitness.brier_delta
        - 0.60 * fitness.worst_asset_brier_delta
        - 0.40 * fitness.worst_horizon_brier_delta
        - 0.25 * fitness.log_loss_delta
        - 0.50 * fitness.calibration_error
        + 0.001 * fitness.stability
        + 0.0005 * fitness.fold_wins
        # Validation-market count is a coverage gate, not a reward: a 0.001
        # per-market bonus would swamp the ~0.0005 Brier differences.
        - fitness.complexity_penalty
        - fitness.source_cost_penalty
        + fitness.diversity_bonus
    )


def rank(scored: Sequence[Scored]) -> tuple[Scored, ...]:
    """Return best first; ties break on genome id for deterministic ledgers."""
    return tuple(sorted(scored, key=lambda row: (-quality(row.fitness), row.genome.id)))


def _additive_jitter(rng: random.Random, scale: float,
                     additive_probability: float = 0.85) -> float:
    """Most mutations add capacity or signal; occasional subtraction avoids drift."""
    magnitude = rng.random() * scale
    return magnitude if rng.random() < additive_probability else -magnitude


def mate(
    stronger: Scored,
    weaker: Scored,
    offspring_id: str,
    *,
    seed: int,
    size_growth: float = 1.125,
    mutation_rate: float = 0.12,
) -> Genome:
    """Create one larger child, inheriting most structural genes from the fitter parent."""
    rng = random.Random(seed)
    a, b = stronger.genome, weaker.genome
    if a.id == b.id:
        raise ValueError("parents must have distinct ids")
    asset_conditioning = a.asset_conditioning if rng.random() < 0.80 else b.asset_conditioning
    if rng.random() < mutation_rate / 2:
        asset_conditioning = rng.choice(ASSET_CONDITIONING)

    width = max(8, int(round(((a.width + b.width) / 2) * size_growth)))
    depth = max(a.depth, b.depth)
    if rng.random() < mutation_rate:
        depth += 1
    hidden_multiplier = max(1.0, (a.hidden_multiplier + b.hidden_multiplier) / 2
                            + _additive_jitter(rng, 0.10))
    dropout = (a.dropout + b.dropout) / 2 + _additive_jitter(rng, 0.01)
    learning_rate = (a.learning_rate + b.learning_rate) / 2 + _additive_jitter(rng, 0.00002)
    regularization = (a.regularization + b.regularization) / 2 + _additive_jitter(rng, 0.002)
    dropout = min(0.40, max(0.0, dropout))
    learning_rate = min(0.002, max(0.00001, learning_rate))
    regularization = min(0.20, max(0.0, regularization))

    kind = a.kind if rng.random() < 0.75 else b.kind
    nonlinearity = a.nonlinearity if rng.random() < 0.70 else b.nonlinearity
    if rng.random() < mutation_rate:
        nonlinearity = rng.choice(NONLINEARITIES)
    extra_source = a.extra_source if a.extra_source != "none" else b.extra_source
    if extra_source == "none" and rng.random() < mutation_rate:
        extra_source = rng.choice(EXTRA_SOURCES[1:])
    arbitrage = a.arbitrage_family if a.arbitrage_family != "none" else b.arbitrage_family
    if arbitrage == "none" and rng.random() < mutation_rate / 2:
        arbitrage = rng.choice(ARBITRAGE_FAMILIES[1:])

    return Genome(
        id=offspring_id,
        kind=kind,
        width=width,
        depth=depth,
        nonlinearity=nonlinearity,
        hidden_multiplier=hidden_multiplier,
        dropout=dropout,
        learning_rate=learning_rate,
        regularization=regularization,
        asset_conditioning=asset_conditioning,
        extra_source=extra_source,
        arbitrage_family=arbitrage,
        generation=max(a.generation, b.generation) + 1,
        parents=(a.id, b.id),
    )


def next_generation(
    scored: Sequence[Scored],
    target_size: int = 100,
    *,
    seed: int = 42,
    elite_fraction: float = 1 / 3,
    breeding_fraction: float = 2 / 3,
    size_growth: float = 1.125,
    mutation_rate: float = 0.12,
) -> Generation:
    """Keep the elite third, mate the best two thirds, retire the rest."""
    if target_size < 2:
        raise ValueError("target_size must be at least 2")
    ordered = rank(scored)
    if len(ordered) < 2:
        raise ValueError("at least two scored genomes are required")

    elite_count = min(target_size, max(1, int(round(target_size * elite_fraction))))
    breeder_count = max(2, min(len(ordered), int(round(len(ordered) * breeding_fraction))))
    elite = tuple(row.genome for row in ordered[:elite_count])
    pool = ordered[:breeder_count]
    retired = tuple(row.genome for row in ordered[breeder_count:])
    offspring: list[Genome] = []
    generation_number = max(row.genome.generation for row in ordered) + 1

    for index in range(target_size - len(elite)):
        pair = random.Random(seed + 1000 * generation_number + index).sample(pool, 2)
        stronger, weaker = sorted(pair, key=lambda row: (-quality(row.fitness), row.genome.id))
        child = mate(
            stronger, weaker,
            offspring_id="g%02d_child%03d" % (generation_number, index),
            seed=seed + 10000 * generation_number + index,
            size_growth=size_growth,
            mutation_rate=mutation_rate,
        )
        offspring.append(child)
    return Generation(generation_number, elite, tuple(offspring), retired)


Evaluator = Callable[[Genome], Fitness]


def seed_population(kinds: Sequence[str], target_size: int = 100,
                    *, seed: int = 42, generation: int = 0) -> tuple[Genome, ...]:
    """Create a deterministic review-only starting population across asset-agnostic kinds."""
    if not kinds or target_size < 2:
        raise ValueError("kinds must be non-empty and target_size >= 2")
    rng = random.Random(seed)
    result = []
    for index in range(target_size):
        result.append(Genome(
            id="g%02d_seed%03d" % (generation, index),
            kind=rng.choice(tuple(kinds)),
            width=rng.choice((48, 64, 80, 96)),
            depth=rng.choice((1, 2, 3)),
            nonlinearity=rng.choice(NONLINEARITIES),
            hidden_multiplier=rng.choice((1.5, 2.0, 2.5)),
            dropout=round(rng.uniform(0.05, 0.15), 4),
            learning_rate=round(rng.uniform(0.00015, 0.00035), 7),
            regularization=round(rng.uniform(0.01, 0.04), 4),
            asset_conditioning=rng.choice(ASSET_CONDITIONING),
            extra_source=rng.choice(EXTRA_SOURCES),
            arbitrage_family=rng.choice(ARBITRAGE_FAMILIES),
            generation=generation,
        ))
    return tuple(result)


def evolve(
    evaluator: Evaluator,
    initial_population: Sequence[Genome],
    *,
    generations: int = 3,
    target_size: int = 100,
    seed: int = 42,
) -> tuple[tuple[Generation, ...], tuple[Scored, ...]]:
    """Run review-only generations; the evaluator owns all chronological scoring."""
    if generations < 1:
        raise ValueError("generations must be at least 1")
    population = tuple(initial_population)
    history: list[Generation] = []
    final: tuple[Scored, ...] = ()
    for index in range(generations):
        scored = tuple(Scored(genome, evaluator(genome)) for genome in population)
        generation = next_generation(scored, target_size, seed=seed + index)
        history.append(generation)
        population = generation.population
        final = scored
    final = tuple(Scored(genome, evaluator(genome)) for genome in population)
    return tuple(history), final
