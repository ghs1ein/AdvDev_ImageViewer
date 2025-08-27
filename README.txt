first open a server using port 8080. If 8080 is already being used use a different port
If required, change the path to your own path
     python -m http.server 8080 -d /hd2/codes/advdev_tonemap/tool/image_viewer
 
Forward the port 8080 to your local machine using VS code (same as you do for tensorboard)
 
Open the browser and go to localhost:8080
You must already have at least json file under json/xxx.json
There also must be a json_list.txt that lists all json files
if you run create_json.py, the list will be automatically generated
Click on the .html file (json_select.html).
Works best with Firefox as of now

Important !!! Once you are done, close the port else it will remained blocked
    fuser -k 8080/tcp

Create a json for the dataset which you want to display.
To display the table for image comparison, change to the respective json filename in image_compare.js