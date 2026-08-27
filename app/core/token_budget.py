import tiktoken


encoding=tiktoken.get_encoding("cl100k_base")

def count_tokens(message_list:list)->int:
    raw_text=" ".join(msg['content'] for msg in message_list)
    tokens=encoding.encode(raw_text)
    
    return len(tokens)




def limit_message_count(message_list:list,max_limit:int):
    system_message = None
    
    if message_list and message_list[0]['role'] == 'system':
        system_message = message_list[0]
        message_list = message_list[1:] 
    trimmed = message_list[-max_limit:]
    
    if system_message is None:
        
        return trimmed
    else :
        return [system_message]+trimmed

def truncate_messages(message_list:list,max_tokens:int):
   
    
    while len(message_list)>1 and  max_tokens< count_tokens(message_list):
        if message_list[0]['role']=="system":
            message_list.pop(1)
        else:
            message_list.pop(0)
    
    return message_list
         

if __name__ == "__main__":
    messages = [{"role": "system", "content": "You are a helpful assistant."}]
    for i in range(25):
        messages.append({"role": "user", "content": f"Message number {i}"})

    print("Before:", len(messages), "messages")

    limited = limit_message_count(messages, max_limit=20)

    print("After:", len(limited), "messages")
    print("First message role:", limited[0]['role'])
    print("First message content:", limited[0]['content'])
    print("Last message content:", limited[-1]['content'])