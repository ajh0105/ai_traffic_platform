FROM node:20-alpine
WORKDIR /app

# 의존성 먼저 설치 (레이어 캐시)
COPY package.json ./
RUN npm install

# 소스 복사 (런타임에는 compose 볼륨이 덮어씀 / HMR)
COPY . .

EXPOSE 5173
CMD ["npm", "run", "dev"]
