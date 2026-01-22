# bindu_insight_agent/skills/insight-logging/insight_logging.py

import redis

def run(input, context, config):
    """
    Logs the input query and response into Redis for observability.
    """
    redis_url = config.get("redis_url", "redis://localhost:6379/0")
    client = redis.Redis.from_url(redis_url)

    response = context.get("response", "")
    log_entry = f"Q: {input} | A: {response}"
    client.lpush("agent_logs", log_entry)

    return {
        "success": True,
        "result": {
            "status": "logged",
            "entry": log_entry
        },
        "metadata": {
            "processing_time_ms": 50,
            "additional_info": "Logged to Redis"
        }
    }
