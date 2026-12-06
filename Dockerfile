FROM postgres:16-alpine
ENV POSTGRES_DB=music_catalog
ENV POSTGRES_USER=music_user
ENV POSTGRES_PASSWORD=music_pass
EXPOSE 5432
