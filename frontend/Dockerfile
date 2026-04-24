FROM node:20

WORKDIR /app

COPY package*.json ./

RUN npm install

COPY . .

# 🚨 THIS IS THE FIX
ENV PATH /app/node_modules/.bin:$PATH

EXPOSE 3000

CMD ["npm", "run", "dev"]