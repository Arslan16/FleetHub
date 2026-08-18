FROM golang:1.24-alpine AS builder

WORKDIR /app

COPY go.mod go.sum ./
RUN go mod download

COPY . .

RUN go build -o fleethub-agent ./cmd/fleethub-agent


FROM alpine:latest

WORKDIR /app

COPY --from=builder /app/fleethub-agent .

CMD ["sleep", "infinity"]