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

