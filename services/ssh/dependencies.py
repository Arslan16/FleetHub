from logger import logger

from config import SSH_MANAGER


def get_ssh_manager():
    try:
        return SSH_MANAGER   
    except Exception as exc:
        logger.exception(exc)
