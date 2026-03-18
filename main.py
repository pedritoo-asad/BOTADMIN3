import discord
from discord.ext import commands
from discord import app_commands
import os
from flask import Flask
from threading import Thread

# --- 1. SERVIDOR WEB (PARA MANTENER EL BOT VIVO 24/7) ---
app = Flask('')

@app.route('/')
def home():
    return "¡El bot de Valorant está online!"

def run():
    # Render usa el puerto 8080 por defecto
    app.run(host='0.0.0.0', port=8080)

def keep_alive():
    t = Thread(target=run)
    t.start()

# --- 2. CONFIGURACIÓN DEL BOT ---
# ¡IMPORTANTE! Cambia estos IDs por los de tu servidor
ID_CANAL_BIENVENIDA = 1234567890  # ID del canal de bienvenida
ID_ROL_VERIFICADO = 1234567890    # ID del rol que se da al verificar

RANGOS_VALORANT = ["Hierro", "Bronce", "Plata", "Oro", "Platino", "Diamante", "Ascendente", "Inmortal", "Radiant"]

intents = discord.Intents.default()
intents.members = True 
intents.message_content = True 

class BotValorant(commands.Bot):
    def __init__(self):
        super().__init__(command_prefix="!", intents=intents)

    async def setup_hook(self):
        # Registramos las vistas para que los botones funcionen siempre
        self.add_view(ViewVerificacion())
        self.add_view(ViewRangos())
        await self.tree.sync()

bot = BotValorant()

# --- 3. BIENVENIDA ---
@bot.event
async def on_member_join(member):
    channel = bot.get_channel(ID_CANAL_BIENVENIDA)
    if channel:
        embed = discord.Embed(title="¡Bienvenido/a!", description=f"Hola {member.mention}, pásate por el canal de verificación.", color=0xff4655)
        await channel.send(embed=embed)

@bot.event
async def on_ready():
    print(f'✅ Bot conectado como {bot.user}')

# --- 4. SISTEMA DE VERIFICACIÓN (BOTÓN) ---
class ViewVerificacion(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Verificar Cuenta", style=discord.ButtonStyle.success, custom_id="persistent_v")
    async def verificar(self, interaction: discord.Interaction, button: discord.ui.Button):
        rol = interaction.guild.get_role(ID_ROL_VERIFICADO)
        if rol:
            await interaction.user.add_roles(rol)
            await interaction.response.send_message("✅ ¡Verificado correctamente!", ephemeral=True)
        else:
            await interaction.response.send_message("❌ Error: Rol no encontrado.", ephemeral=True)

# --- 5. SISTEMA DE RANGOS (MENÚ) ---
class ValorantSelect(discord.ui.Select):
    def __init__(self):
        options = [discord.SelectOption(label=r, emoji="🎮") for r in RANGOS_VALORANT]
        super().__init__(placeholder="Elige tu rango de Valorant...", options=options, custom_id="persistent_s")

    async def callback(self, interaction: discord.Interaction):
        rango_nom = self.values[0]
        rol_rango = discord.utils.get(interaction.guild.roles, name=rango_nom)
        
        # Quitar otros rangos de Valorant previos
        roles_server = [discord.utils.get(interaction.guild.roles, name=r) for r in RANGOS_VALORANT]
        await interaction.user.remove_roles(*[r for r in roles_server if r and r in interaction.user.roles])
        
        if rol_rango:
            await interaction.user.add_roles(rol_rango)
            await interaction.response.send_message(f"✅ Ahora eres **{rango_nom}**.", ephemeral=True)

class ViewRangos(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)
        self.add_item(ValorantSelect())

# --- 6. COMANDOS DE CONFIGURACIÓN ---
@bot.tree.command(name="setup_verificacion", description="Mensaje fijo de verificación")
@app_commands.checks.has_permissions(administrator=True)
async def setup_v(interaction: discord.Interaction):
    await interaction.channel.send("Haz clic para verificar tu cuenta:", view=ViewVerificacion())
    await interaction.response.send_message("Panel enviado.", ephemeral=True)

@bot.tree.command(name="setup_rangos", description="Mensaje fijo de rangos")
@app_commands.checks.has_permissions(administrator=True)
async def setup_r(interaction: discord.Interaction):
    await interaction.channel.send("Selecciona tu rango de Valorant:", view=ViewRangos())
    await interaction.response.send_message("Panel enviado.", ephemeral=True)

# --- 7. EJECUCIÓN ---
if __name__ == "__main__":
    keep_alive() # Mantiene el bot despierto en Render/Replit
    TOKEN = os.getenv("DISCORD_TOKEN")
    if TOKEN:
        bot.run(TOKEN)
    else:
        print("❌ ERROR: No se encontró la variable DISCORD_TOKEN")
