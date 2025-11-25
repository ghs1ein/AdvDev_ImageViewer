If you do not have sudo access
    first open a server using port 8080. If 8080 is already being used use a different port
    If required, change the path to your own path

        python -m http.server 8080 -d /hd2/codes/advdev_tonemap/tool/image_viewer

    Forward the port 8080 to your local machine using VS code (same as you do for tensorboard)
    Open the browser and go to localhost:8080

    Important !!! Once you are done, close the port else it will remained blocked
    fuser -k 8080/tcp

If you have sudo rights
        python -m http.server 8080 -d /hd2/codes/advdev_tonemap/tool/image_viewer --bind 0.0.0.0
        sudo ufw allow 8080
 
    Open the browser and go to <remote machine ip>:8080
    The advantage is that you can keep it open and other people can use it

You must already have at least json file under json/xxx.json
There also must be a json_list.txt that lists all json files
if you run create_json.py, the list will be automatically generated
Click on the .html file (json_select.html).
Works best with Firefox as of now

Important !!! Once you are done, close the port else it will remained blocked
    fuser -k 8080/tcp
