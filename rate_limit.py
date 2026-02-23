# import time
# from collections import deque
# from config import MIN_SECONDS_BETWEEN_MESSAGES, MAX_MESSAGES_PER_HOUR

# _last_send_time = 0
# _send_timestamps = deque()

# def _cleanup_old():
#     now = time.time()
#     while _send_timestamps and now - _send_timestamps[0] > 3600:
#         _send_timestamps.popleft()

# async def throttle_send():
#     global _last_send_time
#     now = time.time()

#     # Delay mínimo
#     if now - _last_send_time < MIN_SECONDS_BETWEEN_MESSAGES:
#         to_sleep = MIN_SECONDS_BETWEEN_MESSAGES - (now - _last_send_time)
#         time.sleep(to_sleep)

#     _cleanup_old()
#     if len(_send_timestamps) >= MAX_MESSAGES_PER_HOUR:
#         # Muito simples: espera até expirar uma mensagem
#         oldest = _send_timestamps[0]
#         to_sleep = 3600 - (now - oldest)
#         if to_sleep > 0:
#             time.sleep(to_sleep)

#     _last_send_time = time.time()
#     _send_timestamps.append(_last_send_time)


# import time
# from collections import deque

# from config import MIN_SECONDS_BETWEEN_MESSAGES, MAX_MESSAGES_PER_HOUR

# _last_send_time = 0
# _send_timestamps = deque()

# def _cleanup_old():
#     now = time.time()
#     while _send_timestamps and now - _send_timestamps[0] > 3600:
#         _send_timestamps.popleft()

# def throttle_send():
#     """
#     Controla rate limit:
#     - Delay mínimo entre mensagens
#     - Máximo por hora
#     """
#     global _last_send_time
#     now = time.time()

#     # Delay mínimo entre mensagens
#     if now - _last_send_time < MIN_SECONDS_BETWEEN_MESSAGES:
#         to_sleep = MIN_SECONDS_BETWEEN_MESSAGES - (now - _last_send_time)
#         print(f"⏳ Esperando {to_sleep:.1f}s (rate limit)...")
#         time.sleep(to_sleep)

#     _cleanup_old()

#     # Máximo por hora
#     if len(_send_timestamps) >= MAX_MESSAGES_PER_HOUR:
#         oldest = _send_timestamps[0]
#         to_sleep = 3600 - (now - oldest)
#         if to_sleep > 0:
#             print(f"⏳ Esperando {to_sleep:.1f}s (limite horário)...")
#             time.sleep(to_sleep)

#     _last_send_time = time.time()
#     _send_timestamps.append(_last_send_time)
#     print(f"✅ Rate limit OK. Próxima msg possível em {MIN_SECONDS_BETWEEN_MESSAGES}s")


# rate_limit.py
import time
from collections import deque
from config import MIN_SECONDS_BETWEEN_MESSAGES, MAX_MESSAGES_PER_HOUR

_last_send_time = 0
_send_timestamps = deque()

def _cleanup_old():
    now = time.time()
    while _send_timestamps and now - _send_timestamps[0] > 3600:
        _send_timestamps.popleft()

def throttle_send():
    """
    Controla rate limit:
    - Delay mínimo entre mensagens
    - Máximo por hora
    """
    global _last_send_time
    now = time.time()

    # Delay mínimo entre mensagens
    if now - _last_send_time < MIN_SECONDS_BETWEEN_MESSAGES:
        to_sleep = MIN_SECONDS_BETWEEN_MESSAGES - (now - _last_send_time)
        print(f"⏳ Esperando {to_sleep:.1f}s (rate limit)...")
        time.sleep(to_sleep)

    _cleanup_old()

    # Máximo por hora
    if len(_send_timestamps) >= MAX_MESSAGES_PER_HOUR:
        oldest = _send_timestamps[0]
        to_sleep = 3600 - (now - oldest)
        if to_sleep > 0:
            print(f"⏳ Esperando {to_sleep:.1f}s (limite horário)...")
            time.sleep(to_sleep)

    _last_send_time = time.time()
    _send_timestamps.append(_last_send_time)
    print(f"✅ Rate limit OK. Próxima msg possível em {MIN_SECONDS_BETWEEN_MESSAGES}s")
