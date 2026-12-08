import json
H="sensor.grow_tent_humidity_raw"; T="sensor.grow_tent_temperature_raw"; F="switch.extract_fan_1"
def onset(e): return ("{% set s = states."+e+" %}{% set n = now().timestamp() %}"
 "{% if s is none %}{{ n }}{% elif not is_number(s.state) %}{{ as_timestamp(s.last_changed) }}"
 "{% elif n - as_timestamp(s.last_reported) > 180 %}{{ as_timestamp(s.last_reported) }}{% else %}0{% endif %}")
ts=lambda e:"{{ state_attr('"+e+"', 'timestamp') | float(0) }}"
def since(prev,cond): return "{{ 0 if (problem or not ("+cond+")) else (now_ts if (is_start or "+prev+" < 1000000000) else "+prev+") }}"
v={
 "now_ts":"{{ now().timestamp() }}",
 "is_start":"{{ trigger is defined and trigger.id == 'start' }}",
 "h_onset":onset(H),"t_onset":onset(T),
 "problem":"{{ h_onset | float(0) > 0 or t_onset | float(0) > 0 }}",
 "onset":"{{ ([h_onset | float(0), t_onset | float(0)] | select('gt', 0) | list | min) if problem else 0 }}",
 "prev_off":ts("input_datetime.grow_tent_sensor_offline_since"),
 "off_since":"{{ ([prev_off, onset] | min if prev_off > 1000000000 else onset) if problem else 0 }}",
 "fault":"{{ problem and (now_ts - off_since) >= 180 }}",
 "prev_tts":ts("input_datetime.grow_tent_sensor_last_tts"),
 "tts_due":"{{ problem and (now_ts - off_since) >= 600 and (prev_tts < 1000000000 or (now_ts - prev_tts) >= 3600) }}",
 "tts_new":"{{ now_ts if tts_due else (prev_tts if problem else 0) }}",
 "rh":"{{ states('"+H+"') | float(0) }}","temp":"{{ states('"+T+"') | float(0) }}",
 "hi_prev":ts("input_datetime.grow_tent_rh_high_since"),"lo_prev":ts("input_datetime.grow_tent_rh_low_since"),
 "cold_prev":ts("input_datetime.grow_tent_cold_since"),"warm_prev":ts("input_datetime.grow_tent_warm_since"),
 "hi_new":since("hi_prev","rh >= 70"),"lo_new":since("lo_prev","rh <= 65"),
 "cold_new":since("cold_prev","temp < 16"),"warm_new":since("warm_prev","temp > 17"),
 "rh_prev":"{{ is_state('input_boolean.grow_tent_extract_humidity_demand', 'on') }}",
 "cp_prev":"{{ is_state('input_boolean.grow_tent_extract_cold_pause', 'on') }}",
 "fault_prev":"{{ is_state('input_boolean.grow_tent_climate_sensor_fault', 'on') }}",
 "rh_demand":"{{ true if (hi_new > 0 and now_ts - hi_new >= 120) else (false if (lo_new > 0 and now_ts - lo_new >= 180) else rh_prev) }}",
 "cold_pause":"{{ true if (cold_new > 0 and now_ts - cold_new >= 120) else (false if (warm_new > 0 and now_ts - warm_new >= 300) else cp_prev) }}",
 "paused":"{{ is_state('input_boolean.grow_tent_extract_manual_pause', 'on') }}",
 "fan":"{{ states('"+F+"') }}",
 "fan_age":"{{ now().timestamp() - (as_timestamp(states."+F+".last_changed, 0) if states."+F+" is not none else 0) }}",
 "desired":"{% if paused %}none{% elif fault %}on{% elif problem %}none{% elif cold_pause %}off{% elif rh_demand %}on{% else %}off{% endif %}",
 "do_switch":"{{ desired in ['on', 'off'] and fan in ['on', 'off'] and desired != fan and (fan_age >= 180 or (desired == 'on' and fault)) }}",
}
tc=lambda t:{"condition":"template","value_template":t}
def latch(var,prev,ent,alias): return {"alias":alias,"if":[tc("{{ "+var+" != "+prev+" }}")],"then":[{"if":[tc("{{ "+var+" }}")],"then":[{"action":"input_boolean.turn_on","target":{"entity_id":ent}}],"else":[{"action":"input_boolean.turn_off","target":{"entity_id":ent}}]}]}
items="[{'e': 'input_datetime.grow_tent_rh_high_since', 'v': hi_new, 'p': hi_prev}, {'e': 'input_datetime.grow_tent_rh_low_since', 'v': lo_new, 'p': lo_prev}, {'e': 'input_datetime.grow_tent_cold_since', 'v': cold_new, 'p': cold_prev}, {'e': 'input_datetime.grow_tent_warm_since', 'v': warm_new, 'p': warm_prev}, {'e': 'input_datetime.grow_tent_sensor_offline_since', 'v': off_since, 'p': prev_off}, {'e': 'input_datetime.grow_tent_sensor_last_tts', 'v': tts_new, 'p': prev_tts}]"
cfg={
 "alias":"Grow Tent - Extract fan humidity controller",
 "description":("Controls switch.extract_fan_1 (extract fan) 24h on humidity. "
  "RH demand latches ON after RH>=70% continuously 2 min, OFF after RH<=65% continuously 3 min. "
  "Cold pause latches after temp<16C 2 min, releases after temp>17C 5 min (16-17C holds). Normal switching needs fan unchanged >=3 min. "
  "Sensor offline = humidity or temp non-numeric (onset = last_changed) or no report for >3 min (onset = last_reported). "
  "Fault after 3 min offline: fan forced ON (skips dwell, overrides cold pause) and HA persistent notification. "
  "Spoken warning to the phone after 10 min continuous offline, then hourly until recovery. "
  "MANUAL PAUSE (input_boolean.grow_tent_extract_manual_pause) stops ALL fan switching by this automation including fault run and cold pause; alerts still fire. "
  "Timers persist in input_datetime helpers (0 = cleared); RH/temp qualification restarts on HA start. Evaluated every minute (up to ~1 min latency)."),
 "triggers":[{"trigger":"time_pattern","minutes":"/1","id":"tick"},{"trigger":"homeassistant","event":"start","id":"start"},
   {"trigger":"state","entity_id":"input_boolean.grow_tent_extract_manual_pause","id":"pause"}],
 "conditions":[],
 "variables":v,
 "actions":[
  {"alias":"Persist timers","repeat":{"for_each":"{{ "+items+" }}","sequence":[{"if":[tc("{{ (repeat.item.v | float(0) - repeat.item.p | float(0)) | abs > 0.5 }}")],"then":[{"action":"input_datetime.set_datetime","target":{"entity_id":"{{ repeat.item.e }}"},"data":{"timestamp":"{{ repeat.item.v | float(0) }}"}}]}]}},
  latch("rh_demand","rh_prev","input_boolean.grow_tent_extract_humidity_demand","Humidity demand latch"),
  latch("cold_pause","cp_prev","input_boolean.grow_tent_extract_cold_pause","Cold pause latch"),
  latch("fault","fault_prev","input_boolean.grow_tent_climate_sensor_fault","Sensor fault latch"),
  {"alias":"Fault dashboard notice","if":[tc("{{ fault and not fault_prev }}")],"then":[{"action":"persistent_notification.create","data":{"notification_id":"grow_tent_sensor_fault","title":"Grow tent sensor fault","message":"Grow tent humidity/temperature sensor offline or stale since {{ off_since | timestamp_custom('%H:%M %d %b') }}. Extract fan is being run (unless manual pause is on). Chilling risk."}}],
   "else":[{"if":[tc("{{ fault_prev and not fault }}")],"then":[{"action":"persistent_notification.dismiss","data":{"notification_id":"grow_tent_sensor_fault"}}]}]},
  {"alias":"Cold pause dashboard notice","if":[tc("{{ cold_pause and not cp_prev }}")],"then":[{"action":"persistent_notification.create","data":{"notification_id":"grow_tent_cold_pause","title":"Grow tent cold - extraction paused","message":"Grow tent below 16°C ({{ temp }}°C, RH {{ rh }}%). Extract fan paused until above 17°C for 5 min."}}],
   "else":[{"if":[tc("{{ cp_prev and not cold_pause }}")],"then":[{"action":"persistent_notification.dismiss","data":{"notification_id":"grow_tent_cold_pause"}}]}]},
  {"alias":"Spoken offline warning","if":[tc("{{ tts_due }}")],"then":[{"action":"notify.mobile_app_<PHONE>","continue_on_error":True,"data":{"message":"TTS","data":{"tts_text":"Warning. The grow tent humidity and temperature sensor has been offline for {{ ((now_ts - off_since) / 60) | round(0) | int }} minutes.","priority":"high","ttl":0}}}]},
  {"alias":"Switch extract fan","if":[tc("{{ do_switch }}")],"then":[{"if":[tc("{{ desired == 'on' }}")],"then":[{"action":"switch.turn_on","target":{"entity_id":F},"continue_on_error":True}],"else":[{"action":"switch.turn_off","target":{"entity_id":F},"continue_on_error":True}]}]},
 ],
 "mode":"single","max_exceeded":"silent"}
json.dump(cfg,open('controller.json','w'),indent=1)
print(len(json.dumps(cfg)))
