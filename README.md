# weather-notification

Push diário (06:40 BRT) dizendo se há chance de chuva > 50% entre 07h e 19h. Open-Meteo + ntfy.sh + GitHub Actions, custo zero.

## Setup
1. Instale o app **ntfy** no celular e assine um tópico longo e aleatório (ex.: `chuva-x7k29qd81m`).
2. Suba este repo no GitHub. Em Settings > Secrets and variables > Actions, crie `LAT`, `LON` e `NTFY_TOPIC`.
3. Aba Actions > daily-rain-notification > Run workflow para testar.

## Teste local
```
LAT=-23.55 LON=-46.63 python notify.py              # só imprime a mensagem
LAT=-23.55 LON=-46.63 NTFY_TOPIC=meu-topico python notify.py   # envia o push
```
