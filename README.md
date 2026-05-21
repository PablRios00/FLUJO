# FLUJO

**Sistema multiagente de automatizacion inteligente de procesos**

![Python](https://img.shields.io/badge/Python-3.12-3776AB?logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-0.115-009688?logo=fastapi&logoColor=white)
![LangGraph](https://img.shields.io/badge/LangGraph-Multiagent-111827)
![Next.js](https://img.shields.io/badge/Next.js-15-000000?logo=nextdotjs&logoColor=white)
![TypeScript](https://img.shields.io/badge/TypeScript-5-3178C6?logo=typescript&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-pgvector-4169E1?logo=postgresql&logoColor=white)
![Redis](https://img.shields.io/badge/Redis-7-DC382D?logo=redis&logoColor=white)
![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?logo=docker&logoColor=white)

FLUJO automatiza la recepcion, clasificacion, extraccion, decision y ejecucion de acciones sobre mensajes de negocio. Cuatro agentes especializados trabajan sobre un grafo LangGraph, con cola asincrona Celery, memoria semantica en pgvector y un dashboard Next.js en tiempo real.

## Demo en vivo

Dashboard publico: `https://tu-url-de-vercel.vercel.app/dashboard`

Email de prueba: `flujo.demo@gmail.com`

Envia un email a `flujo.demo@gmail.com` y observa como se procesa en tiempo real en el dashboard. Tambien puedes usar el formulario publico en la URL raiz del frontend para probar el sistema sin enviar un email real.

> Anade aqui el GIF o video de 30 segundos cuando despliegues la demo final: llegada del mensaje, procesamiento en el dashboard, trazas de agentes y respuesta generada.

## Arquitectura

```mermaid
flowchart LR
  Gmail[Gmail / Formulario demo] --> N8N[n8n webhook]
  N8N --> API[FastAPI /api/messages/ingest]
  API --> Redis[(Redis broker)]
  Redis --> Celery[Celery worker]
  Celery --> Graph[LangGraph StateGraph]
  Graph --> C[Agente clasificador]
  C --> E[Agente extractor]
  E --> M[pgvector memoria semantica]
  E --> R[Reglas de negocio]
  M --> D[Agente de decision]
  R --> D
  D --> X[Agente ejecutor]
  X --> Resend[Resend email]
  X --> Slack[Slack]
  X --> DB[(PostgreSQL + pgvector)]
  DB --> API
  API --> WS[Socket.IO]
  WS --> Dashboard[Next.js dashboard]
```

## Instalacion local

1. Clona el repositorio:

```bash
git clone <repo-url>
cd FLUJO
```

2. Crea el archivo de entorno:

```bash
cp .env.example .env
```

3. Rellena las variables necesarias:

```env
OPENAI_API_KEY=
RESEND_API_KEY=
SLACK_BOT_TOKEN=
SLACK_CHANNEL_ID=
N8N_WEBHOOK_SECRET=
```

4. Arranca el sistema completo:

```bash
docker compose up --build
```

Servicios locales:

- Frontend: `http://localhost:3000`
- Backend API: `http://localhost:8000`
- Healthcheck: `http://localhost:8000/health`
- n8n: `http://localhost:5678`
- PostgreSQL: `localhost:5432`
- Redis: `localhost:6379`

## Agentes

1. **Clasificador**: categoriza mensajes como soporte tecnico, consulta comercial, queja, spam, urgente u otro.
2. **Extractor**: obtiene nombre, email, producto, numero de pedido, urgencia, sentimiento y temas clave.
3. **Decision con memoria**: consulta interacciones similares del cliente en pgvector, evalua reglas activas y decide la accion.
4. **Ejecutor**: envia respuestas por Resend, notifica Slack, actualiza memoria del cliente o envia a revision humana.

El sistema funciona con OpenAI si `OPENAI_API_KEY` esta configurada. Sin clave, usa heuristicas de respaldo para poder desarrollar y ensenar el flujo localmente.

## Decisiones tecnicas

**LangGraph sobre LangChain clasico**: FLUJO necesita un grafo de estado explicito, nodos observables y control claro sobre el paso de informacion entre agentes. LangGraph encaja mejor que una cadena lineal.

**pgvector sobre Pinecone**: reduce coste y complejidad operativa para una demo portfolio. PostgreSQL guarda los datos relacionales y la memoria semantica en el mismo sistema.

**Celery sobre procesamiento sincrono**: los mensajes pueden tardar por llamadas LLM, Slack o email. Celery evita bloquear la API y permite reintentos con backoff.

**Resend sobre SMTP**: tiene API limpia, buena entregabilidad, configuracion sencilla y plan gratuito suficiente para la demo.

## API principal

- `POST /api/messages/ingest`: recibe mensajes desde n8n, formulario o webhook.
- `GET /api/messages`: historial paginado con filtros.
- `GET /api/messages/{id}`: detalle completo con resultados de agentes.
- `GET /api/dashboard/stats`: metricas principales del sistema.
- `GET/POST/PUT/DELETE /api/rules`: CRUD de reglas de negocio.
- `POST /api/feedback/{message_id}`: correccion humana.
- Socket.IO en `/socket.io`: eventos `message_received`, `agent_progress`, `message_completed`, `message_failed`, `queue_update`.

## Configuracion n8n + Gmail

1. Crea una cuenta Gmail para la demo.
2. Activa contrasenas de aplicaciones en Google.
3. En n8n, crea un workflow con Gmail Trigger cada 2 minutos.
4. Normaliza el payload con estos campos:

```json
{
  "source": "email",
  "sender_email": "cliente@empresa.com",
  "sender_name": "Cliente",
  "subject": "Necesito ayuda",
  "raw_content": "Contenido del email",
  "webhook_secret": "el valor de N8N_WEBHOOK_SECRET"
}
```

5. Haz POST a `https://tu-backend.railway.app/api/messages/ingest`.

## Configuracion Slack

Para notificaciones reales necesitas el **Bot User OAuth Token** de Slack, no el Client Secret. Esta en `OAuth & Permissions` y empieza por `xoxb-`. Tambien necesitas el ID del canal, que suele empezar por `C`.

Variables:

```env
SLACK_BOT_TOKEN=xoxb-...
SLACK_CHANNEL_ID=C...
```

El bot necesita el permiso `chat:write` y debe estar instalado en el workspace y anadido al canal.

## Despliegue

- Backend: Railway usando `/backend/Dockerfile`.
- Frontend: Vercel desde `/frontend`.
- n8n: VPS con Docker.
- Base de datos: PostgreSQL con extension `vector`.
- Redis: Railway, Upstash o instancia Docker en VPS.

## Variables de entorno

Consulta [`.env.example`](.env.example) para la lista completa. Para una demo completa necesitaras:

- `OPENAI_API_KEY`
- `RESEND_API_KEY`
- `SLACK_BOT_TOKEN`
- `SLACK_CHANNEL_ID`
- `DEMO_EMAIL_ADDRESS`
- `N8N_WEBHOOK_SECRET`
