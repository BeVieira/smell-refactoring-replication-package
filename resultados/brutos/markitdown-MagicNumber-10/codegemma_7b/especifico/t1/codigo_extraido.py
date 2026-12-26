    MAX_RETRIES = 3
    DELAY_BETWEEN_RETRIES = 2

    def _retry_operation(self, operation):
        """Retries the operation if it fails."""
        attempt = 0
        while attempt < MAX_RETRIES:
            try:
                return operation()  # Attempt the operation
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt < MAX_RETRIES - 1:
                    time.sleep(DELAY_BETWEEN_RETRIES)  # Wait before retrying
                attempt += 1
        # If all attempts fail, raise the last exception
        raise Exception(f"Operation failed after {MAX_RETRIES} attempts.")

