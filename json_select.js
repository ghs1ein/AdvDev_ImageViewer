let selectedImages = [];

document.addEventListener("DOMContentLoaded", function () {
    const table = document.getElementById("imageTable");
});

// Fetch the json data and save it in ram
function readFileList() {
  // Fetch the 'filelist.txt' file from the server (it should be publicly accessible)
  fetch('json_list.txt')
    .then(response => {
      // Ensure the response is valid and convert it to text
      if (!response.ok) {
        throw new Error('Network response was not ok');
      }
      return response.text();
    })
    .then(text => {
      // Split the file content by newline to get an array of filenames
      const filenames = text.split('\n').map(line => line.trim()).filter(line => line !== '');
      console.log('Filenames:', filenames);
      CreateTable(filenames)
    })
    .catch(error => {
      console.error('Error fetching the file list:', error);
    });
}

// Call the function to read the file list
readFileList();

// Show the table on button click
function CreateTable(filenames) {
    const table = document.getElementById("imageTable");
    document.getElementById("imageTable").innerHTML = "";
    // Use DocumentFragment for better performance
    const tbody = document.createElement("tbody");

    filenames.forEach(filename => {
        console.log('Processing:', filename);
        // Here you can add logic to load or process each file as needed
        let row = document.createElement("tr");
        let cell = document.createElement("td");
        let button = document.createElement("button");
        button.type = 'button';
        button.textContent = filename;
        button.onclick = () => openNewPage(filename);
        cell.appendChild(button);
        row.appendChild(cell);
        tbody.appendChild(row);
      });

    
    table.appendChild(tbody);
}

function openNewPage(jsonFile) {
  const url = `image_compare.html?jsonFile=${jsonFile}`; // Passing userId as a query parameter
  window.open(url, '_blank'); // Open the new page in a new tab/window
}

// Create "Back to Top" button dynamically
document.addEventListener("DOMContentLoaded", function () {
    const topButton = document.createElement("button");
    topButton.id = "backToTop";
    topButton.innerHTML = "⬆ Top";
    topButton.style.display = "none";
    document.body.appendChild(topButton);
    
    // Show the button when scrolling down
    window.addEventListener("scroll", function () {
        if (window.scrollY > 300) {
            topButton.style.display = "block";
        } else {
            topButton.style.display = "none";
        }
    });

    // Smooth scroll to top when clicked
    topButton.addEventListener("click", function () {
        window.scrollTo({ top: 0, behavior: "smooth" });
    });
});

// function clearCacheAndReload() {
//   // Check if the 'nocache' query parameter is already present in the URL to avoid multiple reloads
//   if (window.location.href.indexOf('nocache') === -1) {
//     // Clear localStorage and sessionStorage if needed
//     localStorage.clear();
//     sessionStorage.clear();
//     // Optionally, force reload with a unique query parameter to bypass the cache
//     let currentUrl = window.location.href;
//     window.location.href = currentUrl + '?nocache=' + new Date().getTime();
//   }
// }

// Call the function to clear cache and reload the page
clearCacheAndReload();