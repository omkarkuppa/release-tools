from email import generator
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText

def CreateDraftEmail(ToEmail, Subject, HtmlBody, OutputPath):
    '''
    Create an Draft Email Message

    Args:
        ToEmail (str): The recipient's email address.
        Subject (str): The subject of the email.
        HtmlBody (str): The HTML body of the email.
        OutputPath (str): The file path to save the email draft.
    Returns:
        None
    '''
    Msg = MIMEMultipart('alternative')
    # Lets message know this is Draft email
    Msg.add_header('X-Unsent', '1')

    Msg['Subject'] = Subject
    Msg['To']      = ToEmail
    Body = MIMEText(HtmlBody, 'html')
    Msg.attach(Body)

    with open(OutputPath, 'w') as outfile:
        gen = generator.Generator(outfile)
        gen.flatten(Msg)