bucket="env-layer-deployments"
timestamp=$(date +%F_%T)
key="common-${timestamp}.zip"

# Other devs might not need this
export AWS_PROFILE=clik

aws s3 cp layer.zip s3://${bucket}/${key}
