# API Cost Breakdown

## Overview
This document provides detailed API cost breakdown for HeroAI operations, including OpenAI (GPT-4o-mini, Whisper, Embeddings) and Tavily API costs. It analyzes costs per operation, monthly cost estimates, caching impact, and ROI of caching implementation.

## API Pricing (as of 2024)

### OpenAI Pricing

| Service | Model | Pricing | Notes |
|---------|-------|---------|-------|
| **Chat Completion** | GPT-4o-mini | $0.15/1M input tokens, $0.60/1M output tokens | Used for evaluation |
| **Chat Completion** | GPT-4 | $2.50/1M input tokens, $10/1M output tokens | Alternative (not used) |
| **Transcription** | Whisper | $0.006/minute | Used for audio transcription |
| **Embeddings** | text-embedding-3-small | $0.02/1M tokens | Used for RAG |

### Tavily Pricing

| Service | Pricing | Notes |
|---------|---------|-------|
| **Search API** | $0.01/query | Used for question research |

## Cost per Operation

### Evaluation (GPT-4o-mini)

**Typical Request**:
- Input: ~1,500 tokens (question + answer + prompt)
- Output: ~500 tokens (evaluation response)
- **Cost**: (1,500 × $0.15/1M) + (500 × $0.60/1M) = $0.000225 + $0.0003 = **$0.000525 per evaluation**

**With RAG Context**:
- Input: ~2,500 tokens (question + answer + RAG context + prompt)
- Output: ~500 tokens
- **Cost**: (2,500 × $0.15/1M) + (500 × $0.60/1M) = $0.000375 + $0.0003 = **$0.000675 per evaluation**

**Cost Range**: $0.0005 - $0.0007 per evaluation

### Question Generation (GPT-4o-mini)

**Typical Request**:
- Input: ~2,000 tokens (Tavily research + RAG context + prompt)
- Output: ~300 tokens (question text)
- **Cost**: (2,000 × $0.15/1M) + (300 × $0.60/1M) = $0.0003 + $0.00018 = **$0.00048 per question**

**Cost Range**: $0.0004 - $0.0006 per question

### Audio Transcription (Whisper)

**Typical Request**:
- 1 minute audio
- **Cost**: 1 × $0.006 = **$0.006 per minute of audio**

**Cost Range**: $0.006 - $0.06 per transcription (1-10 minutes)

### Embedding Generation (text-embedding-3-small)

**Typical Request**:
- ~500 tokens (question + answer text)
- **Cost**: 500 × $0.02/1M = **$0.00001 per embedding**

**Cost Range**: $0.00001 - $0.0001 per embedding (depending on text length)

### Tavily Research

**Typical Request**:
- 1 query per question generation
- **Cost**: **$0.01 per query**

**Cost Range**: $0.01 per query (fixed)

## Monthly Cost Estimates

### Scenario 1: Small Scale (100 users)

**Assumptions**:
- 100 active users
- 10 evaluations per user per month
- 5 questions generated per user per month
- 2 audio transcriptions per user per month (1 minute each)
- 20 embeddings per user per month (Q&A pairs)

**Cost Breakdown**:
| Operation | Count | Cost per Operation | Total Cost |
|-----------|-------|-------------------|------------|
| **Evaluations** | 1,000 | $0.0006 | $0.60 |
| **Question Generation** | 500 | $0.0005 | $0.25 |
| **Audio Transcription** | 200 | $0.006 | $1.20 |
| **Embeddings** | 2,000 | $0.00001 | $0.02 |
| **Tavily Research** | 500 | $0.01 | $5.00 |
| **Total** | - | - | **$7.07/month** |

### Scenario 2: Medium Scale (1,000 users)

**Assumptions**:
- 1,000 active users
- 10 evaluations per user per month
- 5 questions generated per user per month
- 2 audio transcriptions per user per month
- 20 embeddings per user per month

**Cost Breakdown**:
| Operation | Count | Cost per Operation | Total Cost |
|-----------|-------|-------------------|------------|
| **Evaluations** | 10,000 | $0.0006 | $6.00 |
| **Question Generation** | 5,000 | $0.0005 | $2.50 |
| **Audio Transcription** | 2,000 | $0.006 | $12.00 |
| **Embeddings** | 20,000 | $0.00001 | $0.20 |
| **Tavily Research** | 5,000 | $0.01 | $50.00 |
| **Total** | - | - | **$70.70/month** |

### Scenario 3: Large Scale (10,000 users)

**Assumptions**:
- 10,000 active users
- 10 evaluations per user per month
- 5 questions generated per user per month
- 2 audio transcriptions per user per month
- 20 embeddings per user per month

**Cost Breakdown**:
| Operation | Count | Cost per Operation | Total Cost |
|-----------|-------|-------------------|------------|
| **Evaluations** | 100,000 | $0.0006 | $60.00 |
| **Question Generation** | 50,000 | $0.0005 | $25.00 |
| **Audio Transcription** | 20,000 | $0.006 | $120.00 |
| **Embeddings** | 200,000 | $0.00001 | $2.00 |
| **Tavily Research** | 50,000 | $0.01 | $500.00 |
| **Total** | - | - | **$707.00/month** |

## Caching Impact

### Evaluation Caching

**Cache Hit Rate Target**: 30-50%

**Without Caching** (1,000 evaluations):
- Cost: 1,000 × $0.0006 = **$0.60**

**With 40% Cache Hit Rate**:
- Cache hits: 400 × $0 = $0
- Cache misses: 600 × $0.0006 = $0.36
- **Total**: **$0.36** (40% savings)

**Monthly Savings**:
- Small scale: $0.24/month
- Medium scale: $2.40/month
- Large scale: $24.00/month

### Embedding Caching

**Cache Hit Rate Target**: 40-60%

**Without Caching** (2,000 embeddings):
- Cost: 2,000 × $0.00001 = **$0.02**

**With 50% Cache Hit Rate**:
- Cache hits: 1,000 × $0 = $0
- Cache misses: 1,000 × $0.00001 = $0.01
- **Total**: **$0.01** (50% savings)

**Monthly Savings**:
- Small scale: $0.01/month
- Medium scale: $0.10/month
- Large scale: $1.00/month

### Question Generation Caching

**Cache Hit Rate Target**: 20-30%

**Without Caching** (500 questions):
- Cost: 500 × ($0.0005 + $0.01) = **$5.25** (includes Tavily)

**With 25% Cache Hit Rate**:
- Cache hits: 125 × $0 = $0
- Cache misses: 375 × ($0.0005 + $0.01) = $3.94
- **Total**: **$3.94** (25% savings)

**Monthly Savings**:
- Small scale: $1.31/month
- Medium scale: $13.13/month
- Large scale: $131.25/month

### Transcription Caching

**Cache Hit Rate Target**: 20-30%

**Without Caching** (200 transcriptions):
- Cost: 200 × $0.006 = **$1.20**

**With 25% Cache Hit Rate**:
- Cache hits: 50 × $0 = $0
- Cache misses: 150 × $0.006 = $0.90
- **Total**: **$0.90** (25% savings)

**Monthly Savings**:
- Small scale: $0.30/month
- Medium scale: $3.00/month
- Large scale: $30.00/month

## Total Caching Savings

| Scale | Evaluation | Embedding | Question Gen | Transcription | **Total Savings** |
|-------|-----------|-----------|--------------|--------------|-------------------|
| **Small (100 users)** | $0.24 | $0.01 | $1.31 | $0.30 | **$1.86/month** |
| **Medium (1,000 users)** | $2.40 | $0.10 | $13.13 | $3.00 | **$18.63/month** |
| **Large (10,000 users)** | $24.00 | $1.00 | $131.25 | $30.00 | **$186.25/month** |

**Annual Savings**: $22.32 - $2,235/year depending on scale

## ROI of Caching Implementation

### Development Cost
- **Caching Implementation**: ~3 days development time
- **Cost**: 3 days × $100/hour × 8 hours = **$2,400**

### Break-even Analysis

| Scale | Monthly Savings | Break-even Time |
|-------|----------------|-----------------|
| **Small** | $1.86 | 1,290 months (not worth it) |
| **Medium** | $18.63 | 129 months (10.75 years) |
| **Large** | $186.25 | 13 months (1.08 years) |

**Note**: Caching provides additional benefits beyond cost savings:
- **Latency Reduction**: 40-60% faster responses
- **User Experience**: Faster feedback improves engagement
- **Scalability**: Reduces API rate limit issues

**Conclusion**: Caching ROI is positive at medium-large scale, but the latency and UX benefits make it valuable at all scales.

## Cost Optimization Strategies

### 1. User-Provided API Keys (Current Model)

**Benefits**:
- **Zero API Costs**: Users pay for their own usage
- **Scalability**: Costs don't scale with user count
- **Fair Usage**: Users control their spending

**Cost Impact**: Eliminates $7-707/month in API costs

### 2. Caching (Implemented)

**Benefits**:
- **Cost Reduction**: 25-50% reduction in API calls
- **Latency Reduction**: 40-60% faster responses
- **User Experience**: Better perceived performance

**Cost Impact**: Saves $1.86-186.25/month (if we provided keys)

### 3. Model Selection

**GPT-4o-mini vs GPT-4**:
- GPT-4o-mini: $0.0006 per evaluation
- GPT-4: $0.003 per evaluation (5x more expensive)
- **Savings**: 80% cost reduction with GPT-4o-mini

**Why GPT-4o-mini**:
- Sufficient quality for evaluation
- 5x cost savings
- Faster responses

### 4. Batch Operations

**Embedding Batching**:
- Batch 100 embeddings: 1 API call vs 100 calls
- **Savings**: Reduces API overhead (minimal cost impact)

**Question Generation Batching**:
- Pre-generate common questions
- **Savings**: Reduces real-time generation costs

## Cost Projections

### Year 1 Projections (If We Provided Keys)

| Month | Users | API Costs (No Cache) | API Costs (With Cache) | Savings |
|-------|-------|---------------------|----------------------|---------|
| **Month 1-3** | 0-50 | $0-3.50 | $0-2.10 | $0-1.40 |
| **Month 4-6** | 50-200 | $3.50-14 | $2.10-8.40 | $1.40-5.60 |
| **Month 7-9** | 200-500 | $14-35 | $8.40-21 | $5.60-14 |
| **Month 10-12** | 500-1,000 | $35-70 | $21-42 | $14-28 |

### Scaling Projections (If We Provided Keys)

| Year | Users | API Costs (No Cache) | API Costs (With Cache) | Annual Savings |
|------|-------|---------------------|----------------------|----------------|
| **Year 1** | 1,000 | $70/month | $42/month | $336/year |
| **Year 2** | 5,000 | $350/month | $210/month | $1,680/year |
| **Year 3** | 10,000 | $700/month | $420/month | $3,360/year |

## Conclusion

HeroAI's API cost structure:

1. **User-Provided Keys Model**: Eliminates $7-707/month in API costs (most significant optimization)
2. **Caching**: Reduces costs by 25-50% (if we provided keys)
3. **Model Selection**: GPT-4o-mini provides 80% cost savings vs GPT-4
4. **Efficient Operations**: Optimized prompts and operations minimize token usage

**Key Insight**: The user-provided API keys model is the most significant cost optimization, eliminating all API costs from infrastructure. Caching provides additional benefits (latency, UX) even if users pay for their own API usage.

