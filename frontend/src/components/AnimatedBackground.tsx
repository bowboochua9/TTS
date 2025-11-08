export const AnimatedBackground = () => {
  return (
    <div className="fixed inset-0 -z-10 bg-gray-100">
      {/* Subtle grid pattern for formal look */}
      <div 
        className="absolute inset-0 opacity-5"
        style={{
          backgroundImage: 'linear-gradient(#1e3a8a 1px, transparent 1px), linear-gradient(90deg, #1e3a8a 1px, transparent 1px)',
          backgroundSize: '20px 20px'
        }}
      />
    </div>
  );
};
