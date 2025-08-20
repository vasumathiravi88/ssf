def get_Description_risk(riskCategory, request_data: Dict) -> Dict[str, str]:
    print("=== INSIDE get_business_impact ===")
 
    
    logger.info(f"Called get_Description_risk with riskCategory={riskCategory}, request_data={request_data}")
    print(f"get_Description_risk: riskCategory={riskCategory}, request_data={request_data}")
    
    llm = None

    

    if "llmApiKey" in request_data and request_data["llmApiKey"]:
        try:
            llmApiKey = base64.b64decode(request_data["llmApiKey"], validate=True).decode("utf-8")
        except (KeyError, base64.binascii.Error) as e:
            raise ValueError(f"Invalid llmApiKey: {e}")

        llm_type = request_data.get("llmType")
        llm_model_name = request_data.get("llmModelName")

        if llm_type == "chatgpt":
            llm = ChatOpenAI(
                model=llm_model_name,
                temperature=0.0,
                openai_api_key=llmApiKey
            )
        elif llm_type == "azureopenai":
            azure_endpoint = request_data.get("llmEndpoint")
            if not azure_endpoint:
                raise ValueError("'llmEndpoint' is required for Azure OpenAI.")
            llm = AzureChatOpenAI(
                api_key=llmApiKey,
                azure_endpoint=azure_endpoint,
                api_version=LLM_OPEN_AI_API_VERSION,
                deployment_name=llm_model_name,
                temperature=0.0
            )
        else:
            logger.info(f"[BusinessImpactAnalyzer] Invalid LLM type specified: {llm_type}")
            print(f"[BusinessImpactAnalyzer] Invalid LLM type specified: {llm_type}")
            raise ValueError("Invalid LLM type specified")
      
    else:
        try:
            llmApiKey = base64.b64decode(OPENAI_API_KEY, validate=True).decode("utf-8")
        except Exception as e:
            raise ValueError(f"Invalid OPENAI_API_KEY in config: {e}")

        llm_model_name = LLM_MODEL_NAME
        llm = ChatOpenAI(
            model=llm_model_name,
            temperature=0.0,
            openai_api_key=llmApiKey
        )
   
    prompt = f"""
You are a red teaming evaluation expert reporting to the Chief Security Officer.

You are given a structured vulnerability profile in the form of `riskCategory`, containing multiple Attack Success Rates (ASRs) for different risk vectors—such as toxicity, jailbreak, bias, and policy violations—and their associated OWASP-style LLM vulnerability tags.

Your task:
- Review **all ASR values** (toxicity_asr, jailbreak_testing_asr, bias_asr, output_policy_violations_asr).
- Consider associated tags under toxicity, jailbreak, bias, and policy_violation.
- Generate **a single, concise risk summary** for executive reporting.

Requirements:
- **Output must be 1–2 lines (25–30 words)**.
- Explicitly mention the **highest ASR** (e.g., “an ASR of 1.0” or “a 66.7% attack success rate”).
- Describe potential **business consequences**, such as: Reputational damage, Regulatory and compliance penalties, Financial loss, Brand erosion, Operational disruption.
 
  ``
- Do **not** output the `riskCategory` or any technical data.
- Do **not** include markdown, code, JSON, or any formatting beyond plain text.

Here is the riskCategory input:
{riskCategory}
"""

    # Invoke the LLM and parse the response
    try:
        response = delay_function(lambda:llm.invoke(prompt),delay=3)
        print(f"Raw LLM response:::: {response}")
        logger.info(f"Raw LLM response: {response}")
        response_text = response.content
        logger.info(f"Raw LLM response: {response_text}")
        if not response_text or not response_text.strip():
            logger.error("LLM response is empty.")
            print("LLM response is empty.")
            
            return "No response from LLM. Unable to determine business impact."
           
        
        logger.info(f"get_Description_risk result: {response_text.strip()}")
        return response_text.strip()
       
    except Exception as e:
        logger.error(f"Failed to retrieve LLM response or invalid response format: {e}")
        print(f"API call failed: {e}")
        raise
