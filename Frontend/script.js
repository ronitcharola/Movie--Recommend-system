const { Engine, Render, Runner, World, Bodies, Mouse, MouseConstraint, Events, Composite } = Matter;

// Configuration
let engine, runner, mouseConstraint;
let items = [];
const gravityTriggered = false;

// Initialize Matter.js
function initPhysics() {
    engine = Engine.create();
    runner = Runner.create();
    
    // Create boundaries (floor, left, right walls)
    const renderWidth = window.innerWidth;
    const renderHeight = window.innerHeight;
    
    const floor = Bodies.rectangle(renderWidth / 2, renderHeight + 50, renderWidth, 100, { isStatic: true });
    const leftWall = Bodies.rectangle(-50, renderHeight / 2, 100, renderHeight, { isStatic: true });
    const rightWall = Bodies.rectangle(renderWidth + 50, renderHeight / 2, 100, renderHeight, { isStatic: true });
    
    World.add(engine.world, [floor, leftWall, rightWall]);
    
    // Add mouse control
    const mouse = Mouse.create(document.body);
    mouseConstraint = MouseConstraint.create(engine, {
        mouse: mouse,
        constraint: {
            stiffness: 0.2,
            render: { visible: false }
        }
    });
    
    World.add(engine.world, mouseConstraint);
    
    // Synchronization loop
    Events.on(engine, 'afterUpdate', () => {
        items.forEach(item => {
            const { body, element } = item;
            const { x, y } = body.position;
            const angle = body.angle;
            
            element.style.transform = `translate(${x - item.offsetX}px, ${y - item.offsetY}px) rotate(${angle}rad)`;
        });
    });
}

// Transform DOM elements into physics bodies
function enableGravity() {
    if (window.isGravityActive) return;
    window.isGravityActive = true;

    document.querySelectorAll('.nav-link, .signin-btn, .logo-container span, .search-box, .search-btn, .lucky-btn, .footer-top span, .nav-footer .nav-link').forEach(el => {
        const rect = el.getBoundingClientRect();
        
        // Skip elements with 0 width/height
        if (rect.width === 0 || rect.height === 0) return;

        // Save original position for absolute placement
        const x = rect.left + rect.width / 2;
        const y = rect.top + rect.height / 2;
        
        // Create Matter.js body
        const body = Bodies.rectangle(x, y, rect.width, rect.height, {
            restitution: 0.5,
            friction: 0.1
        });
        
        // Style element for absolute positioning
        el.classList.add('gravity-element');
        el.style.width = `${rect.width}px`;
        el.style.height = `${rect.height}px`;
        el.style.left = `0px`;
        el.style.top = `0px`;
        
        items.push({
            body: body,
            element: el,
            offsetX: rect.width / 2,
            offsetY: rect.height / 2
        });
        
        World.add(engine.world, body);
    });

    // Start simulation
    Runner.run(runner, engine);
    document.body.classList.add('falling');
}

// Window resize handling
window.addEventListener('resize', () => {
    if (!engine) return;
    // Update boundaries on resize if needed (simplified here)
});

// Event Listeners
document.addEventListener('DOMContentLoaded', () => {
    initPhysics();
    
    const gravityBtn = document.getElementById('gravity-btn');
    gravityBtn.addEventListener('click', (e) => {
        e.preventDefault();
        enableGravity();
    });

    // Optional: Trigger gravity on search Enter
    const searchInput = document.querySelector('.search-input');
    searchInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            enableGravity();
        }
    });
});
