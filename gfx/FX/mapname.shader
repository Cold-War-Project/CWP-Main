Includes = {
	"sharedconstants.fxh"
	"jomini/countrynames.fxh"
	"distance_fog.fxh"
	"fog_of_war.fxh"
}

VertexShader =
{
	MainCode MapNameVertexShader
	{
		Input = "VS_INPUT_MAPNAME"
		Output = "VS_OUTPUT_MAPNAME"
		Code
		[[
			PDX_MAIN
			{
				VS_OUTPUT_MAPNAME Out = MapNameVertexShader( Input, _FlatmapHeight, _FlatmapLerp );
				return Out;
			}
		]]
	}
}

PixelShader =
{
	TextureSampler FontAtlas
	{
		Ref = PdxTexture0
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Clamp"
		SampleModeV = "Clamp"
	}

	# CWP: the flat map is only asked for its size, the switch of the war room theme
	TextureSampler FlatmapTexture
	{
		Ref = Flatmap
		MagFilter = "Linear"
		MinFilter = "Linear"
		MipFilter = "Linear"
		SampleModeU = "Wrap"
		SampleModeV = "Clamp"
	}

	Code
	[[
		// CWP: the switch of the war room theme. Its flat map (gfx/map/textures/cwp_board.dds)
		// is wider for its height than all others (8192 x 3520, theirs 8192 x 3616 or 3624). Asking for the
		// size reads no texture, and all other themes skip every branch marked CWP. The game itself never
		// uses the flat map here but supplies it (seen on Linux). Should it not do so elsewhere, the size is
		// 0 or that of some small stand-in, and names are white in every theme, because black ones can't be
		// read at all on the dark map.
		bool CwpWarRoom()
		{
			float2 Size;
			PdxTex2DSize( FlatmapTexture, Size );
			return Size.x > 2.3f * Size.y || Size.x < 2.0f * Size.y || Size.y < 1.0f;
		}
	]]

	MainCode MapNamePixelShader
	{
		Input = "VS_OUTPUT_MAPNAME"
		Output = "PDX_COLOR"
		Code
		[[
			PDX_MAIN
			{
				float Alpha = CalcAlphaDistanceField( FontAtlas, Input.TexCoord );

				float DayNightModifier = smoothstep( 0.3, 0.35, _DayNightValue );
				float3 Color = lerp( vec3( 0.0 ), vec3( 0.75 ), DayNightModifier * ( 1.0 - _FlatmapLerp ) );
				bool WarRoom = CwpWarRoom(); // CWP
				if ( WarRoom ) { Color = vec3( 0.75 ); } // CWP: plain white, as on the mod's dark map of 2023
				float3 FlatmapColor = Color; // Pre effects color

				// Fog of war
				if ( !WarRoom ) // CWP: would only grey the white
				Color = ApplyFogOfWar( Color, Input.WorldSpacePos );

				// Flatmap color
				Color = lerp( Color, FlatmapColor, _FlatmapLerp);

				return float4( Color, Alpha );
			}
		]]
	}
}


BlendState BlendState
{
	BlendEnable = yes
	SourceBlend = "src_alpha"
	DestBlend = "inv_src_alpha"
	WriteMask = "RED|GREEN|BLUE"
}

RasterizerState RasterizerState
{
	frontccw = yes
}

DepthStencilState DepthStencilState
{
	DepthEnable = no
}


Effect mapname
{
	VertexShader = "MapNameVertexShader"
	PixelShader = "MapNamePixelShader"
}

