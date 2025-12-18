import io
from django.views.generic import View
from django.shortcuts import render
from django.http import HttpResponse
from .forms import GeneratorForm
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import arabic_reshaper
from bidi.algorithm import get_display


class HomeView(View):
    def get(self, request):
        return render(request, 'fake_id_card_generator/index.html', {
            'generator_form': GeneratorForm()
        })

    def post(self, request):
        generator_form = GeneratorForm(request.POST, request.FILES)

        if generator_form.is_valid():
            first_name = generator_form.cleaned_data['first_name']
            last_name = generator_form.cleaned_data['last_name']
            national_code = generator_form.cleaned_data['national_code']
            birthday = generator_form.cleaned_data['birthday']
            father_name = generator_form.cleaned_data['father_name']
            profile_image = generator_form.cleaned_data['image']
            expire_date = '1409/03/11'

            bg = Image.open("static/img/ID-Card.png").convert("RGBA")

            text_layer = Image.new("RGBA", bg.size, (255, 255, 255, 0))
            draw_text = ImageDraw.Draw(text_layer)
            font = ImageFont.truetype("static/fonts/IRANSansWeb.ttf", 30)

            def draw_rtl_text(draw, text, x, y, font, fill=(30, 30, 30, 210)):
                reshaped_text = arabic_reshaper.reshape(text)
                bidi_text = get_display(reshaped_text)
                bbox = draw.textbbox((0, 0), bidi_text, font=font)
                text_width = bbox[2] - bbox[0]
                draw.text((x - text_width, y), bidi_text, font=font, fill=fill)

            draw_rtl_text(draw_text, national_code, 770, 147, font)
            draw_rtl_text(draw_text, first_name, 770, 210, font)
            draw_rtl_text(draw_text, last_name, 770, 275, font)
            draw_rtl_text(draw_text, birthday, 770, 335, font)
            draw_rtl_text(draw_text, father_name, 770, 395, font)
            draw_rtl_text(draw_text, expire_date, 770, 450, font)

            user_img = Image.open(profile_image).convert("RGBA")
            datas = user_img.getdata()
            new_data = []
            for item in datas:
                if item[0] > 200 and item[1] > 200 and item[2] > 200:
                    new_data.append((255, 255, 255, 0))
                else:
                    new_data.append(item)
            user_img.putdata(new_data)

            user_img = user_img.resize((200, 300))

            user_gray = user_img.convert("L")
            user_gray = Image.merge("RGBA", (user_gray, user_gray, user_gray, user_img.split()[3]))

            user_img = Image.blend(user_img, user_gray, alpha=0.8)  # alpha=0.8 یعنی 80٪ سیاه‌وسفید

            bg.paste(user_img, (30, 150), user_img)

            bg = Image.alpha_composite(bg, text_layer)

            buffer = io.BytesIO()
            bg.save(buffer, format="PNG")
            buffer.seek(0)

            response = HttpResponse(buffer, content_type="image/png")
            response["Content-Disposition"] = 'attachment; filename="card.png"'
            return response

        return render(request, 'fake_id_card_generator/index.html', {
            "generator_form": generator_form
        })
