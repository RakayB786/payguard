# PayGuard Notes

## Every time I open a new Terminal
```bash
cd ~/projects/payguard          # go into the project folder
source .venv/bin/activate       # turn on the virtual environment, prompt shows (.venv)
```

## Commands I've learned
```bash
brew install <tool>             # install a developer tool
git add <file>                  # mark a file to be saved
git commit -m "message"         # save a snapshot with a note
git push                        # upload commits to GitHub
docker run hello-world          # test that Docker works
code .                          # open this folder in VS Code
uvicorn main:app --reload       # start the service (Ctrl + C to stop)
pip freeze > requirements.txt   # save the list of libraries
git status                      # see what changed
echo "text" >> file             # add a line to the end of a file
Cmd + T                         # new Terminal tab
```

## Docker commands
```bash
docker build -t <name> <folder>                    # build an image from a Dockerfile
docker run -d --name <name> -p 8000:8000 <image>   # run a container in the background
docker ps                                          # list running containers
docker ps -a                                       # list all containers, including stopped
docker logs <name>                                 # read a container's logs
docker stop <name>                                 # stop a container
docker start <name>                                # start a stopped container
docker rm <name>                                   # delete a stopped container
```


## Docker Compose commands
```bash
docker compose up -d                       # start all project containers in the background
docker compose ps                          # list project containers (add -a for stopped ones)
docker compose stop <service>              # stop one service
docker compose start <service>             # start a stopped service
docker compose logs <service> --tail 20    # last 20 log lines of a service
docker compose exec db psql -U payguard -d payguard -c "SQL"   # run SQL in the database
curl http://localhost:8000/health          # ask the service if it's alive
```

## Progress log
- Session 7 (Dec 13): deep health check, honest health panel, error rate alert
- Session 8 (Dec 14 to 15): automatic restarts, verified no-data alert, INC-003 slow database, latency alert