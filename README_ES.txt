LOS GARAY TRADING PRO LIVE — paquete inicial

QUÉ INCLUYE
- Panel web adaptable a Android (instalable como PWA cuando esté publicado con HTTPS).
- Recepción de alertas webhook desde TradingView.
- Envío de alertas a Telegram.
- Historial de señales.
- Calculadora de riesgo (máximo previsto 1% por operación).
- Script Pine con EMA 9/21, RSI 14, MACD 12/26/9 y filtro de volumen.
- No coloca órdenes ni conecta a una cuenta de bróker.

IMPORTANTE
Este es un prototipo inicial, no una aplicación Android APK terminada ni un servicio ya publicado.
Para que las alertas lleguen desde TradingView se necesita alojar este servidor en internet con HTTPS.
Las notificaciones de Telegram requieren token y chat_id. No compartas esos secretos en el chat.
La notificación del navegador requiere permiso; para avisos push fiables con la app cerrada hace falta integrar Web Push/VAPID en el servidor.

INSTALACIÓN (PC o servidor)
1. Instala Python 3.11 o superior.
2. Abre una terminal dentro de esta carpeta.
3. Ejecuta: pip install -r requirements.txt
4. Copia .env.example a .env y rellena los datos. No subas .env a internet ni a repositorios públicos.
5. La aplicación carga el archivo .env automáticamente al iniciarse.
6. Ejecuta: python app.py
7. Para uso real con TradingView, publica el servidor en un hosting HTTPS y configura la URL pública /webhook en la alerta.

CONFIGURAR TELEGRAM
1. En Telegram busca @BotFather y crea un bot con /newbot.
2. Copia el token en TELEGRAM_BOT_TOKEN.
3. Abre el bot y pulsa Start.
4. Obtén tu chat_id usando un método seguro y colócalo en TELEGRAM_CHAT_ID.
5. Prueba el envío desde POST /api/test-telegram.

CONFIGURAR TRADINGVIEW
1. Abre tradingview.com y entra a Pine Editor.
2. Copia tradingview_garay.pine y añádelo al gráfico.
3. En el indicador cambia la clave webhook para que coincida con WEBHOOK_SECRET del servidor.
4. Crea una alerta con condición “Any alert() function call”.
5. Activa Webhook URL y usa https://TU-DOMINIO/webhook.
6. El ejemplo Pine envía el JSON automáticamente al cierre de la vela. Ajusta y prueba en paper trading antes de confiar en él.

LIMITACIONES IMPORTANTES
- Las señales son filtros técnicos experimentales, no predicciones ni garantías.
- El prototipo no interpreta capturas de pantalla ni dibuja una ventana flotante sobre TradingView.
- La app recibe alertas generadas por TradingView; no lee ni controla la pantalla de otra aplicación.
- El cálculo de Stop/Target usa ATR aproximado y debe validarse para cada activo.
- El límite diario mostrado es una configuración de referencia; el PnL aún no se sincroniza automáticamente con un bróker.
- No uses dinero real hasta probar, revisar y completar controles de riesgo.
