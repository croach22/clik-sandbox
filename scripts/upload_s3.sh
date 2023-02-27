bucket="env-layer-deployments"
timestamp=$(date +%F_%T)
key="common-${timestamp}.zip"

aws s3 cp layer.zip s3://${bucket}/${key}
