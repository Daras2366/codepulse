# AI Coach

For general installation and deployment, use the [project README](../README.md). This guide covers AI Coach behavior and model setup.

## Overview

CodePulse provides deterministic practice recommendations from stored performance data. With a configured Gemini model, it also provides tool-assisted problem recommendations and streaming chat. Current synchronization supports Codeforces and LeetCode.

## Architecture

### Backend Components

1. **PerformanceAnalyzer** ([source](../backend/app/services/performance_analyzer.py))
   - Analyzes user performance from stored data
   - Calculates topic strength, difficulty coverage, consistency, contest performance
   - Returns structured PerformanceProfile

2. **RecommendationService** ([source](../backend/app/services/recommendation_service.py))
   - Generates prioritized recommendations from PerformanceProfile
   - Identifies weak topics, difficulty gaps, consistency issues
   - All calculations are deterministic, no LLM involvement

3. **GeminiService and agents** ([service](../backend/app/services/gemini_service.py), [agents](../backend/app/services/recommendation_agent.py))
   - Configure primary and optional fallback models through environment variables
   - Use tool calling for recommendations and streaming chat; the service also supports a legacy Interactions chat path
   - Apply bounded retries and a PostgreSQL-backed global attempt budget

4. **Recommendations Router** ([source](../backend/app/routers/recommendations.py))
   - `GET /recommendations` - Returns personalized recommendations
   - `POST /ai-coach/chat` - Chat with AI Coach
   - `POST /ai-coach/recommend`, `POST /ai-coach/chat/stream` and `POST /ai-coach/feedback` support Gemini recommendations, streaming chat and feedback
   - AI Coach endpoints require JWT authentication

### Frontend Components

1. **Recommendations API** ([source](../frontend/src/api/recommendations.ts))
   - TypeScript interfaces for recommendation and chat responses
   - API client functions using existing authentication

2. **AI Coach Route** ([source](../frontend/src/routes/ai-coach.tsx))
   - Displays personalized recommendations
   - Interactive chat interface with conversation history
   - Loading, error, and insufficient-data states

## Environment Configuration

### Gemini environment variables

Add these to your backend environment (`.env` file in the `backend/` directory):

```bash
# Gemini AI Coach Configuration
# Get your API key from: https://aistudio.google.com/app/apikey
GEMINI_API_KEY=your-gemini-api-key-here
GEMINI_MODEL=<exact model ID verified for your API key>
# Optional fallback model tried when the primary is unavailable (503/404).
# Verify stream, tool and structured-output support before enabling.
# GEMINI_FALLBACK_MODEL=
# Bounded retries with exponential backoff + jitter for transient errors.
# GEMINI_MAX_RETRIES=1
# GEMINI_RETRY_BASE_DELAY_SECONDS=0.5
# GEMINI_RETRY_MAX_DELAY_SECONDS=8.0
# GEMINI_TIMEOUT_SECONDS=30
# GEMINI_REQUESTS_PER_MINUTE=5
# GEMINI_REQUESTS_PER_DAY=20
# AI_COACH_RECOMMEND_CACHE_TTL_SECONDS=86400
```

### How to Get a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Sign in with your Google account
3. Click "Create API Key"
4. Copy the API key
5. Add it to your backend `.env` file as `GEMINI_API_KEY`

### Find compatible models without using quota unexpectedly

From `backend/`, run `python scripts/test_gemini_models.py --list` to list exact
model identifiers. Then run, for example,
`python scripts/test_gemini_models.py --models MODEL_ID --capabilities text stream tools structured`.
The script makes one request per selected capability per model, with no retries.
Chat uses `generate_content_stream` and tool calling; recommendations use
`generate_content`, tool calling, and structured JSON. The Interactions probe
checks the legacy chat path. A successful probe is a compatibility indication,
not a quota guarantee. HTTP 429 means quota or rate limits, 503 means overload,
404 means the model is unavailable, and 401/403 means authentication or access.

Set `GEMINI_MODEL` on Render to an ID that passed the required probes. Set
`GEMINI_FALLBACK_MODEL` only if a second model passed. Quota settings count
every attempt, including retries and fallback requests, in PostgreSQL. Apply
`alembic upgrade head` before deploying this change. Recommendation responses
are cached for 24 hours and AI generation starts only when requested.

## Verification

1. Sign in to CodePulse
2. Sync at least one platform (Codeforces or LeetCode)
3. Navigate to the AI Coach page (`/ai-coach`)
4. You should see:
   - Personalized recommendations based on your performance
   - Strength and weakness indicators
   - AI Coach chat interface

### Testing the AI Coach Chat

1. With `GEMINI_API_KEY` and `GEMINI_MODEL` configured:
   - Type a question like "What should I practice today?"
   - You should receive a personalized response based on your data

2. Without a Gemini key or model:
   - The chat will show a message indicating AI Coach is not configured
   - Deterministic recommendations still work; AI-generated problem recommendations require Gemini

## API Endpoints

### GET /recommendations

Returns personalized recommendations based on performance analysis.

**Response:**

```json
{
  "recommendations": [
    {
      "category": "topic",
      "title": "Practice Dynamic Programming problems",
      "reason": "Your DP performance is relatively weak...",
      "priority": "high",
      "suggested_activity": "Solve 10 DP problems",
      "target_metric": "10 problems solved",
      "difficulty_suggestion": "medium"
    }
  ],
  "data_quality": {
    "has_topic_data": true,
    "has_submission_data": true,
    "has_contest_data": false,
    "profile_reported_solved": 150,
    "locally_tagged_solved": 120,
    "historical_coverage_days": 90,
    "platform_coverage": ["codeforces", "leetcode"]
  },
  "has_sufficient_data": true
}
```

### POST /ai-coach/chat

Chat with the AI Coach about your performance.

**Request:**

```json
{
  "message": "What should I practice today?",
  "conversation_history": [
    { "role": "user", "content": "How has my performance changed?" },
    { "role": "assistant", "content": "Your rating has been improving..." }
  ]
}
```

**Response:**

```json
{
  "response": "Based on your performance data, I recommend focusing on...",
  "is_configured": true
}
```

## Limitations and Known Issues

### API Key Not Configured

- Chat functionality will be disabled
- Recommendations will still work (deterministic, no LLM required)
- Clear error message shown to user

### Insufficient Data

- If user has no synced platforms or very little activity
- Shows "Insufficient Data" state with guidance to sync platforms
- No fake data or fabricated statistics

### Provider Quota

- Gemini API has free tier limits
- The backend reserves a global request budget before every Gemini attempt, including retries and fallback; daily exhaustion stops further attempts
- Chat streaming reports classified failures as SSE error events; the UI retains the unsent message
- Provider quota may differ by model and Google project; passing a capability probe does not guarantee available quota

### Conversation History

- Limited to 10 messages per request
- Current message limited to 1000 characters; each history message is truncated to 8000 characters
- Not persisted (session-only for MVP)

## Security Considerations

1. **API Key Security**
   - Never commit `.env` file with real API key
   - API key is loaded via environment variables only
   - Never exposed to frontend

2. **User Isolation**
   - All queries scoped to authenticated user ID
   - User ID derived from JWT, not client input
   - Cannot access another user's data

3. **Input Validation**
   - Message length limited to 1000 characters
   - Conversation history limited to 10 messages
   - Validated before sending to Gemini

4. **LLM Context**
   - The recommendation agent bounds prefetched tool context; chat sends validated history and tool results
   - System instructions prevent override

## Testing

### Backend Tests

```bash
cd backend
pytest tests/test_recommendations.py -v
```

### Frontend Build

```bash
cd frontend
npm run build
```

## Troubleshooting

### "AI Coach is not configured"

- Set both `GEMINI_API_KEY` and a verified `GEMINI_MODEL` in the backend environment
- Restart backend server
- Refresh the page

### "Insufficient Data"

- Sync at least one platform (Codeforces or LeetCode)
- Solve some problems to generate meaningful recommendations
- Refresh the AI Coach page

### Chat is unavailable or returns a quota error

- Check Gemini API key is valid
- Check API quota (free tier limits)
- Check network connectivity to Google API

### Recommendations seem incorrect

- Verify platform sync is up to date
- Check that problems have topic tags (for topic recommendations)
- Ensure sufficient historical data (30+ problems recommended)

## Future Enhancements

Potential improvements for future versions:

1. Persistent conversation history
2. Rating prediction with confidence intervals
3. Additional platform synchronization
4. Multi-language support
5. Alternative LLM providers
