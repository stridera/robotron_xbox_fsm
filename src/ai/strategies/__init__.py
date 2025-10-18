"""AI Strategy selection for Robotron AI."""

from .base_strategy import BaseStrategy
from .default_strategy import DefaultStrategy
from .expert_fsm_v6 import ExpertFSMv6Strategy

__all__ = ['BaseStrategy', 'DefaultStrategy', 'ExpertFSMv6Strategy', 'get_strategy']


def get_strategy(strategy_name: str = 'default') -> BaseStrategy:
    """
    Get an AI strategy by name.

    Args:
        strategy_name: Name of strategy ('default', 'expert_fsm_v6')

    Returns:
        Instance of the requested strategy
    """
    strategies = {
        'default': DefaultStrategy,
        'expert_fsm_v6': ExpertFSMv6Strategy,
    }

    strategy_class = strategies.get(strategy_name.lower())
    if strategy_class is None:
        available = ', '.join(strategies.keys())
        raise ValueError(f"Unknown strategy '{strategy_name}'. Available: {available}")

    return strategy_class()
