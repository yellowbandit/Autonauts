"""Main entry point for Autonauts Agent."""
import argparse
import logging
import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from autonauts_agent.config import config
from autonauts_agent.agent import AutonautsAgent


def setup_logging(level: str = "INFO", log_file: str = None):
    """Setup logging configuration."""
    log_level = getattr(logging, level.upper(), logging.INFO)

    handlers = [logging.StreamHandler(sys.stdout)]
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        handlers.append(logging.FileHandler(log_file))

    logging.basicConfig(
        level=log_level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=handlers
    )


def main():
    parser = argparse.ArgumentParser(description='Autonomous Autonauts Agent')
    parser.add_argument('--debug', action='store_true', default=True,
                       help='Enable debug overlay')
    parser.add_argument('--no-debug', dest='debug', action='store_false',
                       help='Disable debug overlay')
    parser.add_argument('--config', type=str, default='config/config.yaml',
                       help='Path to config file')
    parser.add_argument('--log-level', type=str, default='INFO',
                       choices=['DEBUG', 'INFO', 'WARNING', 'ERROR'],
                       help='Logging level')
    parser.add_argument('--log-file', type=str, default='logs/autonauts_agent.log',
                       help='Log file path')

    args = parser.parse_args()

    # Setup logging
    setup_logging(args.log_level, args.log_file)
    logger = logging.getLogger(__name__)

    logger.info("Starting Autonauts Agent")
    logger.info(f"Debug mode: {args.debug}")
    logger.info(f"Config: {args.config}")

    # Load config
    try:
        config.load(args.config)
    except FileNotFoundError:
        logger.error(f"Config file not found: {args.config}")
        return 1

    # Create and run agent
    agent = AutonautsAgent(debug=args.debug)

    if not agent.initialize():
        logger.error("Failed to initialize agent")
        return 1

    try:
        agent.run()
    except KeyboardInterrupt:
        logger.info("Interrupted by user")
    except Exception as e:
        logger.exception(f"Agent error: {e}")
        return 1
    finally:
        agent.shutdown()

    logger.info("Agent stopped")
    return 0


if __name__ == '__main__':
    sys.exit(main())