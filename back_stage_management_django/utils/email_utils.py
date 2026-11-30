# utils/email_utils.py
import logging
from django.core.mail import EmailMultiAlternatives
from django.conf import settings

logger = logging.getLogger('audit')

def send_html_email(subject, to_email, html_content):
    """
    发送 HTML 格式的邮件
    :param subject: 邮件主题
    :param to_email: 收件人邮箱 (字符串或列表)
    :param html_content: HTML 格式的邮件正文
    :return: bool 成功或失败
    """
    if isinstance(to_email, str):
        to_email = [to_email]

    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body="",  # 纯文本内容（可以留空或放一个提示）
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=to_email
        )
        # 附加 HTML 内容
        msg.attach_alternative(html_content, "text/html")
        msg.send()
        logger.info(f"邮件发送成功: {to_email}, 主题: {subject}")
        return True
    except Exception as e:
        logger.error(f"邮件发送失败: {to_email}, 错误: {str(e)}")
        return False

def send_verify_code_email(to_email, code):
    """
    快捷发送验证码邮件（封装好的 HTML 模板）
    """
    subject = "【系统通知】您的验证码"
    html_content = f"""
    <div style="max-width: 600px; margin: 0 auto; padding: 20px; font-family: Arial, sans-serif; border: 1px solid #ebeef5; border-radius: 8px;">
        <h2 style="color: #409eff; text-align: center;">验证码通知</h2>
        <p>您好！</p>
        <p>您正在进行邮箱验证操作，本次请求的验证码为：</p>
        <div style="text-align: center; margin: 20px 0;">
            <span style="font-size: 32px; font-weight: bold; color: #f56c6c; letter-spacing: 5px;">{code}</span>
        </div>
        <p style="color: #909399; font-size: 13px;">验证码 5 分钟内有效。为了您的账户安全，请勿泄露给他人。</p>
        <p style="color: #909399; font-size: 13px;">如果这不是您本人的操作，请忽略此邮件。</p>
    </div>
    """
    return send_html_email(subject, to_email, html_content)