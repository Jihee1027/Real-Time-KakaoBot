class ReportComparsionValidator:
    @staticmethod
    def is_timestamp_valid(previous_data: dict, json_data: dict) -> bool:
        # See if current json_data timestamp is newer than previous_data timestamp
        prev_timestamp = previous_data.get("email_timestamp", "")
        curr_timestamp = json_data.get("email_timestamp", "")
        return curr_timestamp > prev_timestamp