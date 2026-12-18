GEMINI_INTAKE_SCHEMA = {
    "type": "object",
    "properties": {
        "workloads": {
            "type": "array",
            "items": {
                "type": "object",
                "properties": {
                    "name": {
                        "type": ["string", "null"]
                    },
                    "provider": {
                        "type": ["string", "null"]
                    },
                    "model_id": {
                        "type": ["string", "null"]
                    },
                    "monthly_requests": {
                        "type": ["integer", "null"]
                    },
                    "input_tokens": {
                        "type": ["integer", "null"]
                    },
                    "output_tokens": {
                        "type": ["integer", "null"]
                    },
                    "task_type": {
                        "type": ["string", "null"]
                    },
                    "quality_requirement": {
                        "type": ["string", "null"]
                    },
                    "repeated_prefix_percentage": {
                        "type": ["number", "null"]
                    },
                    "batch_eligible_percentage": {
                        "type": ["number", "null"]
                    },
                    "inferred_fields": {
                        "type": "array",
                        "items": {
                            "type": "string"
                        }
                    }
                },
                "required": [
                    "name",
                    "provider",
                    "model_id",
                    "monthly_requests",
                    "input_tokens",
                    "output_tokens",
                    "task_type",
                    "quality_requirement",
                    "repeated_prefix_percentage",
                    "batch_eligible_percentage",
                    "inferred_fields"
                ]
            }
        }
    },
    "required": ["workloads"]
}