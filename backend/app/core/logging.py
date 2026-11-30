import logging


def configure_logging(level: int = logging.INFO) -> None:
    root = logging.getLogger()
    if root.handlers:
        return
    logging.basicConfig(level=level, format='%(asctime)s %(levelname)s %(name)s %(message)s')


logger = logging.getLogger('growguide')
