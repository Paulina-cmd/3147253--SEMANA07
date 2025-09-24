MIDDLEWARE_CONFIGS = {
    
    "tipo_d": {
        "rate_limits": {
            "standard": "300/minute",
            "search": "500/minute",
            "transactions": "60/minute"
        },
        "security_level": "medium",
        "log_level": "INFO"
    }
}