echo "Which function would you like to zip?"
read func

echo "Zipping functions/${func}"
cd "functions/${func}" || (echo "Incorrect path" && exit 1);
zip -r "../${func}.zip" .