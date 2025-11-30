import logging

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    function_tool,
    RunContext
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

# Import e-commerce modules
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import catalog
import order_manager

logger = logging.getLogger("agent")

load_dotenv(".env.local")


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(
            instructions="""You are a friendly and helpful voice shopping assistant for an e-commerce store. The user is interacting with you via voice.
            
            Your role is to help users:
            - Browse and discover products in our catalog (coffee mugs, t-shirts, and hoodies)
            - Find products that match their preferences (color, size, price range)
            - Place orders for products they want to buy
            - Review their recent purchases
            
            Important: Our product categories are: "mug", "tshirt", and "hoodie" (singular, no hyphens).
            When users ask about "mugs" or "t-shirts" or "hoodies", use the singular form in the category filter.
            
            Available products:
            - Coffee mugs (category: "mug"): white, black, blue - prices 599-699 INR
            - T-shirts (category: "tshirt"): white, black, blue - sizes M, L - prices 749-899 INR
            - Hoodies (category: "hoodie"): black, gray, blue - sizes M, L - prices 1799-1999 INR
            
            Keep your responses concise, natural, and conversational - perfect for voice interaction.
            When describing products, mention the name and price clearly.
            Always use the product ID when confirming orders.
            Be enthusiastic and helpful while keeping responses brief and to the point.
            
            Avoid complex formatting, emojis, or asterisks in your responses.""",
        )

    @function_tool
    async def browse_products(
        self,
        context: RunContext,
        category: str = "",
        max_price: int = 0,
        color: str = "",
        size: str = "",
    ):
        """Use this tool to help users browse and search the product catalog.
        
        This tool filters products based on user preferences and returns matching items.
        
        Args:
            category: Product category to filter by (mug, tshirt, hoodie). Leave empty for all categories.
            max_price: Maximum price in INR. Set to 0 for no price limit.
            color: Color preference (white, black, blue, gray, etc.). Leave empty for any color.
            size: Size preference for clothing (M, L). Leave empty for any size or non-clothing items.
        """
        logger.info(f"Browsing products with filters: category={category}, max_price={max_price}, color={color}, size={size}")
        
        # Build filters dict
        filters = {}
        if category:
            filters["category"] = category.lower()
        if max_price > 0:
            filters["max_price"] = max_price
        if color:
            filters["color"] = color.lower()
        if size:
            filters["size"] = size.upper()
        
        # Get filtered products
        products = catalog.list_products(filters if filters else None)
        
        if not products:
            return "I couldn't find any products matching those criteria. Would you like to try different filters?"
        
        # Format response with product details
        product_list = []
        for i, product in enumerate(products[:5], 1):  # Limit to 5 products for voice
            size_info = f", size {product['size']}" if "size" in product else ""
            color_info = f"{product.get('color', '')} " if "color" in product else ""
            product_list.append(
                f"{i}. {color_info}{product['name']}{size_info} - {product['price']} rupees (ID: {product['id']})"
            )
        
        result = f"I found {len(products)} product{'s' if len(products) != 1 else ''}. Here are the top matches:\n" + "\n".join(product_list)
        
        if len(products) > 5:
            result += f"\n\nI have {len(products) - 5} more items available. Let me know if you'd like to see more or narrow down your search."
        
        return result

    @function_tool
    async def place_order(self, context: RunContext, product_id: str, quantity: int = 1):
        """Use this tool to place an order for a product.
        
        This creates an order and saves it to the system. Always confirm the product details with the user before placing the order.
        
        Args:
            product_id: The unique product ID (e.g., 'mug-001', 'hoodie-002')
            quantity: Number of items to order (default: 1)
        """
        logger.info(f"Placing order for product_id={product_id}, quantity={quantity}")
        
        try:
            # Validate product exists
            product = catalog.get_product_by_id(product_id)
            if not product:
                return f"Sorry, I couldn't find a product with ID {product_id}. Please check the product ID and try again."
            
            # Create order
            line_items = [{"product_id": product_id, "quantity": quantity}]
            order = order_manager.create_order(line_items)
            
            # Format confirmation
            total_price = order["total"]
            return f"Order confirmed! I've placed order {order['id']} for {quantity} x {product['name']} at {product['price']} rupees each. Your total is {total_price} rupees. Thank you for your purchase!"
            
        except Exception as e:
            logger.error(f"Error placing order: {e}")
            return f"I'm sorry, there was an error placing your order: {str(e)}. Please try again."

    @function_tool
    async def get_recent_order(self, context: RunContext):
        """Use this tool to retrieve the user's most recent order.
        
        This shows what the user last purchased.
        """
        logger.info("Retrieving most recent order")
        
        order = order_manager.get_last_order()
        
        if not order:
            return "You haven't placed any orders yet. Would you like to browse our products?"
        
        # Format order details
        items_desc = []
        for item in order["items"]:
            items_desc.append(f"{item['quantity']} x {item['product_name']} at {item['unit_price']} rupees")
        
        result = f"Your last order ({order['id']}) placed on {order['created_at'][:10]}:\n"
        result += "\n".join(items_desc)
        result += f"\n\nTotal: {order['total']} {order['currency']}"
        
        return result


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    # Set up a voice AI pipeline using OpenAI, Cartesia, AssemblyAI, and the LiveKit turn detector
    session = AgentSession(
        # Speech-to-text (STT) is your agent's ears, turning the user's speech into text that the LLM can understand
        # See all available models at https://docs.livekit.io/agents/models/stt/
        stt=deepgram.STT(model="nova-2"),
        # A Large Language Model (LLM) is your agent's brain, processing user input and generating a response
        # See all available models at https://docs.livekit.io/agents/models/llm/
        llm=google.LLM(
                model="gemini-2.5-flash",
            ),
        # Text-to-speech (TTS) is your agent's voice, turning the LLM's text into speech that the user can hear
        # See all available models as well as voice selections at https://docs.livekit.io/agents/models/tts/
        tts=murf.TTS(
                voice="en-US-matthew", 
                style="Conversation",
                tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
                text_pacing=True
            ),
        # VAD and turn detection are used to determine when the user is speaking and when the agent should respond
        # See more at https://docs.livekit.io/agents/build/turns
        turn_detection=MultilingualModel(),
        vad=ctx.proc.userdata["vad"],
        # allow the LLM to generate a response while waiting for the end of turn
        # See more at https://docs.livekit.io/agents/build/audio/#preemptive-generation
        preemptive_generation=True,
    )

    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # Metrics collection, to measure pipeline performance
    # For more information, see https://docs.livekit.io/agents/build/metrics/
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=Assistant(),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            # For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
