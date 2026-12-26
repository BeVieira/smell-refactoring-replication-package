    def retry_operation(operation, max_retries=3, delay=2):
        """Retries the operation if it fails."""
        for attempt in range(max_retries):
            try:
                return operation()  # Attempt the operation
            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                if attempt < max_retries - 1:
                    time.sleep(delay)  # Wait before retrying
        # If all attempts fail, raise the last exception
        raise Exception(f"Operation failed after {max_retries} attempts.")
