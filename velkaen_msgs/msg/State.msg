# Emotional/physical/environmental snapshot (normalized -1..1 unless noted)
builtin_interfaces/Time stamp
float32 arousal
float32 valence
float32 fatigue
float32 hunger
float32 curiosity
float32 social_drive
float32 battery_level   # 0..1 if available, else -1 if unknown
float32 temp_device     # °C, or -1 unknown
float32 env_noise       # 0..1 normalized
float32 env_light       # 0..1 normalized
string[] known_capabilities  # e.g. ["move","greet","beep","track","charge"]
