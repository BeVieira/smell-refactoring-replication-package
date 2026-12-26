    import time
    from typing import Callable

    class RetryOperation:
        def __init__(self, operation: Callable, retries=3, delay=2):
            self.operation = operation
            self.retries = retries
            self.delay = delay

        def __call__(self):
            attempt = 0
            while attempt < self.retries:
                try:
                    return self.operation()  # Attempt the operation
                except Exception as e:
                    print(f"Attempt {attempt + 1} failed: {e}")
                    if attempt < self.retries - 1:
                        time.sleep(self.delay)  # Wait before retrying
                    attempt += 1
            # If all attempts fail, raise the last exception
            raise Exception(f"Operation failed after {self.retries} attempts.")
