import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

logger = logging.getLogger(__name__)

def divide_number(number: int):
  try:
    result = 100 / number
    logger.info("Division successful. Result: %s", result)
    return result
  except ZeroDivisionError:
    logger.exception("Attempted to divide by zero.")
    return None

divide_number(0)
divide_number(5)