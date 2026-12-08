# Use the official Node 24 lightweight image
FROM node:24-alpine

# Set the working directory inside the container
WORKDIR /app

# Copy package files first to cache dependencies
COPY package*.json ./

# Install application dependencies
RUN npm install

# Copy the rest of your project files
COPY . .

# Expose your application's port
EXPOSE 3000

# Start your Node 24 app
CMD ["npm", "run", "dev", "--", "--host"]

