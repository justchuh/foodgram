# # build env
# FROM node:21.7.1-alpine
# WORKDIR /app
# # RUN npm config set registry https://registry.npmmirror.com
# # RUN npm config set registry https://npmjs.org
# RUN npm config set registry https://registry.npmmirror.com
# COPY package.json ./
# RUN npm install --legacy-peer-deps
# COPY . ./
# RUN npm run build
# CMD cp -r build/. /app/result_build/
FROM node:21.7.1-alpine
WORKDIR /app
COPY package.json yarn.lock ./
RUN yarn install --network-timeout 100000
COPY . ./
RUN yarn build
CMD cp -r build/. /app/result_build/