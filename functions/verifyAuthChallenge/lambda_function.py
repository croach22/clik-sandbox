import logging

logger = logging.getLogger()
logger.setLevel(logging.INFO)


def lambda_handler(event, context):
    logger.info("Event %s" % event)
    response = event.get("response")
    request = event.get("request")

    expectedAnswer = request.get("privateChallengeParameters").get("answer")
    challengeAnswer = request.get("challengeAnswer")

    answerCorrect = (
        expectedAnswer and challengeAnswer and (expectedAnswer == challengeAnswer)
    )

    response.update({"answerCorrect": answerCorrect})

    return event
